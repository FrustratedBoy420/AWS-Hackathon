"""Per-socket streaming endpointing and ordered, off-thread local recognition."""
from __future__ import annotations

import asyncio
import re
import time
from collections import deque
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from server.contracts import Delta, Pipeline, Utterance
from server.pipeline import RealPipeline
from server.recordings import write_clip

FRAME_MS = 32
TAIL = 15  # 480 ms
HOTWORDS = "gajar halwa ghee chamach dhai doodh bhuno paani"
# Vocabulary only. No quantities, demo lines or ordered recipe instructions.
HINDI_KITCHEN = (
    "नमक, तेल, घी, चीनी, गाजर, दूध, हलवा, पानी, चम्मच, भूनो, डालो, प्याज़, टमाटर, "
    "अदरक, लहसुन, मिर्च, आटा, चावल, आलू, चाय, चिकन, हल्दी, दही, इलायची, जीरा"
)
Detector = Callable[[bytes], bool]
Recognizer = Callable[[bytes], tuple[str, str]]
Send = Callable[[list[Delta]], Awaitable[None]]


def plausible_text(text: str) -> bool:
    """Reject a damaged turn as a whole. Editing its words could lose a negation."""
    if "\ufffd" in text or re.search(r"([^\s\d])\1{5}", text):
        return False
    # Preserve Indic combining marks. A correction may repeat a word once or twice.
    words = re.sub(r"[,।!?…:;.،—-]+", " ", text.casefold()).split()
    if not words:
        return False
    for width in range(1, 5):
        for i in range(len(words) - 4 * width + 1):
            if words[i : i + 4 * width] == words[i : i + width] * 4:
                return False
    return True


class Silero:
    """Same 64-sample context and recurrent inputs as faster-whisper 1.2.1, one frame at a time."""

    def __init__(self) -> None:
        from faster_whisper.vad import get_vad_model

        self.session = get_vad_model().session
        self.h = np.zeros((1, 1, 128), dtype=np.float32)
        self.c = np.zeros_like(self.h)
        self.context = np.zeros(64, dtype=np.float32)

    def __call__(self, pcm: bytes) -> bool:
        samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / np.float32(32768)
        inputs = np.concatenate((self.context, samples))[None, :]
        out, self.h, self.c = self.session.run(None, {"input": inputs, "h": self.h, "c": self.c})
        self.context = samples[-64:]
        return bool(out.item() >= 0.5)


@dataclass(frozen=True)
class SpeechEngine:
    recognize: Recognizer
    detector: Callable[[], Detector] = Silero
    warm_decoder: Callable[[], None] | None = None
    label: str = "Simulated speech"
    transcribe_file: Callable[[bytes, str], tuple[str, str]] | None = None

    @classmethod
    def local(cls, directory: Path) -> SpeechEngine:
        from faster_whisper import WhisperModel

        if not (directory / "model.bin").is_file():
            raise FileNotFoundError("Run python scripts/fetch_models.py whisper first")
        model = WhisperModel(str(directory), device="cpu", compute_type="int8",
                             local_files_only=True)
        Silero()  # Load the shared ONNX session before accepting audio.

        def recognize(pcm: bytes) -> tuple[str, str]:
            samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / np.float32(32768)
            segments, info = model.transcribe(samples, hotwords=HOTWORDS, vad_filter=True,
                                               condition_on_previous_text=False)
            return "".join(seg.text for seg in segments).strip(), info.language

        def transcribe_file(pcm: bytes, language: str) -> tuple[str, str]:
            # Import already ran VAD. Do not inject the demo recipe as a prompt.
            samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / np.float32(32768)
            segments, info = model.transcribe(
                samples, language=None if language == "auto" else language,
                vad_filter=False, condition_on_previous_text=False, temperature=0,
                beam_size=3, no_repeat_ngram_size=4,
                hotwords=HINDI_KITCHEN if language == "hi" else None,
            )
            return "".join(seg.text for seg in segments).strip(), info.language

        def warm_decoder() -> None:
            segments, _ = model.transcribe(np.zeros(16000, dtype=np.float32),
                                           language="hi", vad_filter=False, beam_size=1,
                                           max_new_tokens=2, temperature=0)
            list(segments)

        return cls(recognize, warm_decoder=warm_decoder, label="Whisper small · CPU INT8",
                   transcribe_file=transcribe_file)


class LiveSpeech:
    """Never await inference on the socket reader. Stop drains both queues in order."""

    def __init__(self, engine: SpeechEngine, sid: str, pipeline: Pipeline, send: Send,
                 clips: Path | None, replay: bool = False, language: str = "auto") -> None:
        self.language = language
        self.replay = replay
        self.engine = engine
        self.sid = sid
        self.pipeline = pipeline
        self.send = send
        self.clips = clips
        self.frames: asyncio.Queue[bytes | None] = asyncio.Queue(938)
        self.segments: asyncio.Queue[tuple[int, int, bytes, float, float, int] | None]
        self.segments = asyncio.Queue(12)
        self.last_voice = time.monotonic()
        self.count = 0
        self.processing = False
        self.detecting = False
        self.failed = False
        self.tasks = [asyncio.create_task(self._detect()), asyncio.create_task(self._decode())]

    @property
    def backlog(self) -> int:
        return self.segments.qsize() + int(self.processing)

    def quiet_ms(self) -> int:
        if self.processing or self.detecting or self.frames.qsize() or self.segments.qsize():
            return 0
        return int((time.monotonic() - self.last_voice) * 1000)

    def feed(self, frame: bytes) -> None:
        # Empty bytes mark an explicit pause. None is reserved for Stop.
        self.frames.put_nowait(frame)

    async def close(self, drain: bool) -> None:
        try:
            if drain and not self.failed:
                await self.frames.put(None)
                await self.tasks[0]
                if not self.failed:
                    await self.tasks[1]
        finally:
            for task in self.tasks:
                task.cancel()
            await asyncio.gather(*self.tasks, return_exceptions=True)

    async def _error(self, reason: str, start: int | None = None, end: int | None = None) -> None:
        if isinstance(self.pipeline, RealPipeline):
            await asyncio.to_thread(self.pipeline.store.incident, self.sid, reason,
                                    (self.count if start is None else start) * 512,
                                    end * 512 if end is not None else None)
        await self.send([Delta(type="error", session_id=self.sid, reason=reason)])

    async def _detect(self) -> None:
        try:
            await self._frames()
        except asyncio.QueueFull:
            self.failed = True
            await self._error("audio_overload_restart_session")
        except Exception:
            self.failed = True
            await self._error("speech_detection_failed")
        else:
            await self.segments.put(None)

    async def _frames(self) -> None:
        detect = self.engine.detector()
        before: deque[bytes] = deque(maxlen=5)
        active: list[bytes] = []
        count = silence = 0
        while True:
            self.detecting = False
            frame = await self.frames.get()
            self.detecting = True
            if frame:
                count += 1
                self.count = count
                voiced = await asyncio.to_thread(detect, frame)
                if voiced:
                    self.last_voice = time.monotonic()
                    if not active:
                        active.extend(before)
                        before.clear()
                    silence = 0
                elif not active:
                    before.append(frame)
                    continue
                else:
                    silence += 1
                active.append(frame)
                if silence < TAIL:
                    if len(active) >= 938:  # Don't interpret a truncated 30 s statement.
                        raise ValueError("Utterance too long")
                    continue
            if active:
                self.segments.put_nowait((count - len(active), count, b"".join(active),
                                          self.last_voice, time.monotonic(), count - silence))
                active.clear()
            if frame is None:
                return
            if not frame:
                before.clear()
                detect = self.engine.detector()

    async def _decode(self) -> None:
        seq = 0
        while (item := await self.segments.get()) is not None:
            start, end, pcm, voice_end, finalized, voiced_frames = item
            self.processing = True
            seq += 1
            try:
                t0 = time.monotonic()
                if self.language != "auto" and self.engine.transcribe_file:
                    text, lang = await asyncio.to_thread(
                        self.engine.transcribe_file, pcm, self.language)
                else:
                    text, lang = await asyncio.to_thread(self.engine.recognize, pcm)
                ms = round((time.monotonic() - t0) * 1000)
                if not plausible_text(text):
                    await self._error("speech_unrecognized", start, end)
                    continue
                utt = Utterance(id=f"{self.sid}-u{seq}", session_id=self.sid, seq=seq,
                                text=text, lang=lang, start_ms=start * FRAME_MS,
                                origin="replay" if self.replay else "live",
                                end_ms=end * FRAME_MS, segment_key=f"{start * 512}:{end * 512}")
                if isinstance(self.pipeline, RealPipeline):
                    timing = {"asr_ms": ms, "voice_end_frame": voiced_frames,
                              "queue_ms": round((t0 - finalized) * 1000),
                              "finalize_ms": round((finalized - voice_end) * 1000)}
                    deltas = await self.pipeline.handle_final(utt, timing=timing,
                                                              voice_end=voice_end)
                else:
                    deltas = await self.pipeline.handle_final(utt)
                if self.clips and isinstance(self.pipeline, RealPipeline):
                    cue = any(d.state and any(st.cue_utterance_id == utt.id
                                              for st in d.state.steps) for d in deltas)
                    name = f"{utt.id}.wav" if cue else f"speech/{utt.id}.wav"
                    try:
                        await asyncio.to_thread(write_clip, self.clips / name, pcm)
                        await asyncio.to_thread(self.pipeline.store.set_clip, utt.id, name)
                        utt.clip_path = name
                    except OSError:
                        await self._error("clip_unavailable", start, end)
                await self.send(deltas)
            except Exception:
                await self._error("speech_processing_failed", start, end)
            finally:
                self.processing = False
