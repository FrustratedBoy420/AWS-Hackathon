"""Single-user recording import. Never write the uploaded container to disk."""
from __future__ import annotations

import asyncio
import io
import logging
import time
import uuid
from collections.abc import Callable, Sequence
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import unquote

import av
import numpy as np
from fastapi import APIRouter, Header, HTTPException, Request
from pydantic import BaseModel, Field, StringConstraints

from server.asr import SpeechEngine
from server.contracts import Utterance
from server.pipeline import RealPipeline
from server.recordings import write_clip

MAX_BYTES = 64 * 1024 * 1024
RATE = 16_000
MAX_SAMPLES = 30 * 60 * RATE
log = logging.getLogger("miraaz.imports")


class Progress(BaseModel):
    id: str
    stage: Literal["decode", "transcribe", "stopping", "done", "failed", "cancelled"] = "decode"
    processed: int = 0
    total: int = 0
    duration_ms: int = 0
    session_id: str | None = None
    error: str | None = None


class EditedCopy(BaseModel):
    title: str = Field(max_length=100)
    lines: list[Annotated[str, StringConstraints(strip_whitespace=True, min_length=1,
                                                max_length=1000)]] = Field(
        min_length=1, max_length=500
    )


class TooLong(ValueError):
    pass


def _format(head: bytes) -> str:
    # Only self-contained audio containers. Never probe arbitrary playlists or URLs.
    if head[:4] == b"RIFF" and head[8:12] == b"WAVE":
        return "wav"
    if head[4:8] == b"ftyp":
        return "mov"
    if head.startswith(b"OggS"):
        return "ogg"
    if head.startswith(b"fLaC"):
        return "flac"
    if head.startswith(b"\x1aE\xdf\xa3"):
        return "matroska"
    if head.startswith(b"ID3") or head[:2] in (b"\xff\xfb", b"\xff\xf3", b"\xff\xf2"):
        return "mp3"
    if head[:2] in (b"\xff\xf1", b"\xff\xf9"):
        return "aac"
    raise ValueError("Unsupported recording")


def decode(raw: io.BytesIO) -> bytes:
    """Downmix and resample in bounded frames, checking the actual decoded duration."""
    fmt = _format(raw.read(16))
    raw.seek(0)
    pcm = bytearray()
    resampler = av.AudioResampler(format="s16", layout="mono", rate=RATE)

    def append(frame: av.AudioFrame | None) -> None:
        for out in resampler.resample(frame):
            if len(pcm) + out.samples * 2 > MAX_SAMPLES * 2:
                raise TooLong
            pcm.extend(out.to_ndarray().tobytes())

    with av.open(raw, mode="r", format=fmt, options={"protocol_whitelist": "pipe"}) as stream:
        if len(stream.streams.audio) != 1 or any(
            not av.stream.Disposition.attached_pic & v.disposition for v in stream.streams.video
        ):
            raise ValueError("Choose one audio track")
        for frame in stream.decode(audio=0):
            if frame.is_corrupt:
                raise ValueError("Corrupt audio")
            append(frame)
        append(None)
    if not pcm:
        raise ValueError("Empty audio")
    return bytes(pcm)


def intervals(pcm: bytes) -> list[tuple[int, int]]:
    """Silero splits long narration near pauses without replaying it in real time."""
    from faster_whisper.vad import get_speech_timestamps

    samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / np.float32(32768)
    spans = get_speech_timestamps(samples, min_speech_duration_ms=160,
                                  min_silence_duration_ms=420, speech_pad_ms=150,
                                  max_speech_duration_s=20)
    return [(int(s["start"]), int(s["end"])) for s in spans]


class Imports:
    """One worker per app. Polling can resume after the browser sleeps or refreshes."""

    def __init__(self, pipe: RealPipeline, speech: SpeechEngine | None, clips: Path) -> None:
        self.pipe, self.speech, self.clips = pipe, speech, clips
        self.job: Progress | None = None
        self.task: asyncio.Task[None] | None = None
        self.receiving = False

    @property
    def busy(self) -> bool:
        return self.receiving or (self.task is not None and not self.task.done())

    def routes(self, recording: Callable[[], bool]) -> APIRouter:
        router = APIRouter(prefix="/api/imports")

        @router.post("", status_code=202)
        async def upload(request: Request, consent: Literal["yes"] = Header(),
                         clips: Literal["yes", "no"] = Header("no"),
                         recipe_title: str = Header("", max_length=1200),
                         language: Literal["auto", "hi", "en"] = Header("auto")) -> Progress:
            if self.busy or recording():
                raise HTTPException(409, "Finish the current recipe first")
            title = unquote(recipe_title).strip()
            if len(title) > 100 or any(not c.isprintable() for c in title):
                raise HTTPException(422, "Invalid title")
            if not self.speech:
                raise HTTPException(503, "Speech recognition is unavailable")
            self.receiving = True
            try:
                data = io.BytesIO()
                async for part in request.stream():
                    if data.tell() + len(part) > MAX_BYTES:
                        raise HTTPException(413, "Recording exceeds 64 MiB")
                    data.write(part)
                data.seek(0)
                self.job = Progress(id=uuid.uuid4().hex)
                self.task = asyncio.create_task(
                    self.run(self.job, data, clips == "yes", language, title)
                )
                return self.job
            finally:
                self.receiving = False

        @router.post("/{sid}/copy", status_code=202)
        async def corrected(sid: str, edit: EditedCopy) -> Progress:
            if self.busy or recording():
                raise HTTPException(409, "Finish the current recipe first")
            try:
                original = self.pipe.store.details(sid)
            except KeyError:
                raise HTTPException(404, "Unknown session") from None
            if original["mode"] not in {"import", "edited"} or original["status"] == "recording":
                raise HTTPException(409, "Only finished imports can be copied")
            self.job = Progress(id=uuid.uuid4().hex)
            self.task = asyncio.create_task(self.process(self.job, edit.title.strip(), edit.lines))
            return self.job

        @router.get("/{key}")
        async def progress(key: str) -> Progress:
            if not self.job or self.job.id != key:
                raise HTTPException(404, "No current import")
            return self.job

        @router.delete("/{key}")
        async def cancel(key: str) -> Progress:
            job = await progress(key)
            if job.stage in {"decode", "transcribe"}:
                job.stage = "stopping"
            return job

        return router

    async def run(self, job: Progress, data: io.BytesIO, keep: bool, language: str,
                  title: str = "") -> None:
        try:
            with data:
                pcm = await asyncio.to_thread(decode, data)
            job.duration_ms = len(pcm) // 32
            spans = await asyncio.to_thread(intervals, pcm)
        except TooLong:
            job.stage, job.error = "failed", "tooLong"
            return
        except (ValueError, OSError, EOFError, av.FFmpegError):
            job.stage, job.error = "failed", "invalidAudio"
            return
        except Exception as exc:
            log.warning("decode failed id=%s error=%s", job.id, type(exc).__name__)
            job.stage, job.error = "failed", "importFailed"
            return
        if job.stage == "stopping":
            job.stage = "cancelled"
            return
        if not spans:
            job.stage, job.error = "failed", "noVoice"
            return
        await self.process(job, title, spans, pcm=pcm, keep=keep, language=language)

    async def process(self, job: Progress, title: str, parts: Sequence[tuple[int, int] | str],
                      *, pcm: bytes = b"", keep: bool = False, language: str = "auto") -> None:
        if job.stage == "stopping":
            job.stage = "cancelled"
            return
        job.stage, job.total = "transcribe", len(parts)
        sid = uuid.uuid4().hex
        try:
            await self.pipe.start(sid, keep)
            job.session_id = sid
            self.pipe.store.begin_capture(sid, "import" if pcm else "edited")
            for seq, part in enumerate(parts, 1):
                if self.stopping(job):
                    start = None if isinstance(part, str) else part[0]
                    self.pipe.store.incident(sid, "cancelled", start, len(pcm) // 2 or None)
                    break
                if isinstance(part, str):
                    await self.pipe.handle_final(Utterance(
                        id=f"{sid}-u{seq}", session_id=sid, seq=seq, text=part,
                        origin="typed", start_ms=0, end_ms=0, segment_key=f"edit-{seq}"
                    ))
                else:
                    a, b = part
                    await self.segment(sid, seq, pcm[a*2:b*2], a, b, keep, language)
                job.processed = seq
            if title:
                self.pipe.title(sid, title)
            if not self.pipe.load(sid)[0].steps:
                self.pipe.store.incident(sid, "noMethod")
        except Exception as exc:
            log.warning("import failed id=%s error=%s", job.id, type(exc).__name__)
            job.error = "importFailed"
            if job.session_id:
                self.pipe.store.incident(sid, "speech_processing_failed")
        finally:
            if job.session_id:
                try:
                    await self.pipe.stop(sid)
                except Exception:
                    job.error = "importFailed"
                finally:
                    self.pipe.forget(sid)
            job.stage = ("failed" if job.error else
                         "cancelled" if job.processed < job.total else "done")

    @staticmethod
    def stopping(job: Progress) -> bool:
        return job.stage == "stopping"

    async def segment(self, sid: str, seq: int, pcm: bytes, start: int, end: int,
                      keep: bool, language: str) -> None:
        t0 = time.monotonic()
        try:
            if self.speech is None:
                raise RuntimeError("Speech recognition is unavailable")
            if self.speech.transcribe_file:
                text, lang = await asyncio.to_thread(self.speech.transcribe_file, pcm, language)
            else:
                text, lang = await asyncio.to_thread(self.speech.recognize, pcm)
        except Exception:
            self.pipe.store.incident(sid, "speech_processing_failed", start, end)
            return
        words = text.casefold().split()
        if not words or "�" in text or any(
            len(set(words[i:i+6])) == 1 for i in range(len(words)-5)
        ):
            self.pipe.store.incident(sid, "speech_unrecognized", start, end)
            return
        utt = Utterance(id=f"{sid}-u{seq}", session_id=sid, seq=seq, origin="replay",
                        start_ms=start // 16, end_ms=end // 16, text=text.strip(), lang=lang,
                        segment_key=f"{start}:{end}")
        ms = round((time.monotonic() - t0) * 1000)
        await self.pipe.handle_final(utt, timing={"asr_ms": ms})
        if keep:
            name = f"speech/{utt.id}.wav"
            try:
                await asyncio.to_thread(write_clip, self.clips / name, pcm)
                self.pipe.store.set_clip(utt.id, name)
            except OSError:
                self.pipe.store.incident(sid, "clip_unavailable", start, end)
