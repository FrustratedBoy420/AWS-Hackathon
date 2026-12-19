"""Per-socket streaming endpointing and ordered, off-thread local recognition."""
from __future__ import annotations

import asyncio
import time
import wave
from collections import deque
from collections.abc import Awaitable, Callable
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from server.contracts import Delta, Pipeline, Utterance

FRAME_MS = 32
TAIL = 15  # 480 ms
HOTWORDS = "gajar halwa ghee chamach dhai doodh bhuno paani"
Detector = Callable[[bytes], bool]
Recognizer = Callable[[bytes], tuple[str, str]]
Send = Callable[[list[Delta]], Awaitable[None]]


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

        def warm_decoder() -> None:
            segments, _ = model.transcribe(np.zeros(16000, dtype=np.float32),
                                           language="hi", vad_filter=False)
            list(segments)

        return cls(recognize, warm_decoder=warm_decoder)


def _save(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        wav.writeframes(pcm)


class LiveSpeech:
    """Never await inference on the socket reader. Stop drains both queues in order."""

    def __init__(self, engine: SpeechEngine, sid: str, pipeline: Pipeline, send: Send,
                 clips: Path | None, replay: bool = False) -> None:
        self.replay = replay
        self.engine = engine
        self.sid = sid
        self.pipeline = pipeline
        self.send = send
        self.clips = clips
        self.frames: asyncio.Queue[bytes | None] = asyncio.Queue(512)
        self.segments: asyncio.Queue[tuple[int, int, bytes] | None] = asyncio.Queue(12)
        self.last_voice = time.monotonic()
        self.processing = False
        self.detecting = False
        self.failed = False
        self.tasks = [asyncio.create_task(self._detect()), asyncio.create_task(self._decode())]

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

    async def _error(self, reason: str) -> None:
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
                self.segments.put_nowait((count - len(active), count, b"".join(active)))
                active.clear()
            if frame is None:
                return
            if not frame:
                before.clear()
                detect = self.engine.detector()

    async def _decode(self) -> None:
        seq = 0
        while (item := await self.segments.get()) is not None:
            start, end, pcm = item
            self.processing = True
            seq += 1
            try:
                t0 = time.monotonic()
                text, lang = await asyncio.to_thread(self.engine.recognize, pcm)
                ms = round((time.monotonic() - t0) * 1000)
                if not text.strip():
                    await self._error("speech_unrecognized")
                    continue
                utt = Utterance(id=f"{self.sid}-u{seq}", session_id=self.sid, seq=seq,
                                text=text, lang=lang, start_ms=start * FRAME_MS,
                                origin="replay" if self.replay else "live",
                                end_ms=end * FRAME_MS, segment_key=f"{start * 512}:{end * 512}")
                deltas = await self.pipeline.handle_final(utt)
                for delta in deltas:
                    if delta.trace is not None:
                        delta.trace["asr_ms"] = ms
                # Save only the accepted cue, and only after explicit opt-in.
                if self.clips and any(d.state and any(step.cue_utterance_id == utt.id
                                                     for step in d.state.steps) for d in deltas):
                    try:
                        await asyncio.to_thread(_save, self.clips / f"{utt.id}.wav", pcm)
                    except OSError:
                        deltas.append(Delta(type="error", session_id=self.sid,
                                            reason="cue_clip_not_saved"))
                await self.send(deltas)
            except Exception:
                await self._error("speech_processing_failed")
            finally:
                self.processing = False
