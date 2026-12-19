"""FastAPI shell: one WebSocket per session, REST for reopening, static web UI."""

from __future__ import annotations

import asyncio
import contextlib
import json
import logging
import re
import time
import uuid
from pathlib import Path
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, TypeAdapter, ValidationError

from server.asr import LiveSpeech, SpeechEngine
from server.contracts import AudioSink, Delta, Pipeline, SessionSummary, Utterance
from server.pipeline import RealPipeline

log = logging.getLogger("miraaz.app")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
TICK_SECONDS = 0.5
FRAME_HEADER = 4  # uint32 little-endian sequence number before each PCM16 frame
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")


class StartMsg(BaseModel):
    type: Literal["start"]
    clips_allowed: bool = False
    mode: Literal["live", "replay", "typed", "wav"] = "live"
    fixture: str = Field(default="halwa", pattern=r"^[A-Za-z0-9_-]{1,40}$")
    speed: float = Field(default=1.0, gt=0, le=10000)


class TextMsg(BaseModel):
    type: Literal["text"]
    text: str = Field(min_length=1, max_length=1000)


class PauseMsg(BaseModel):
    type: Literal["pause"]


class ResumeMsg(BaseModel):
    type: Literal["resume"]


class StopMsg(BaseModel):
    type: Literal["stop"]


class ConfirmMsg(BaseModel):
    type: Literal["confirm"]
    question_id: str = Field(min_length=1, max_length=40)
    accept: bool


ClientMsg = Annotated[
    StartMsg | TextMsg | PauseMsg | ResumeMsg | StopMsg | ConfirmMsg,
    Field(discriminator="type"),
]
_CLIENT_MSG: TypeAdapter[ClientMsg] = TypeAdapter(ClientMsg)


class _Session:
    """Per-socket runtime state. Lives only inside one websocket handler."""

    def __init__(self, ws: WebSocket) -> None:
        self.ws = ws
        self.id = ""
        self.mode: Literal["live", "replay", "typed", "wav"] = "typed"
        self.paused = False
        self.stopped = False
        self.t0 = time.monotonic()
        self.seq = 0
        self._last_speech_end_ms = 0
        self.live: LiveSpeech | None = None
        self.frame_seq: int | None = None
        self.notified_no_audio = False
        self.send_lock = asyncio.Lock()
        self.resume_event = asyncio.Event()
        self.resume_event.set()
        self.tasks: list[asyncio.Task[None]] = []

    def now_ms(self) -> int:
        return int((time.monotonic() - self.t0) * 1000)

    @property
    def last_speech_end_ms(self) -> int:
        if self.live:
            return max(self._last_speech_end_ms, self.now_ms() - self.live.quiet_ms())
        return self._last_speech_end_ms

    @last_speech_end_ms.setter
    def last_speech_end_ms(self, value: int) -> None:
        self._last_speech_end_ms = value

    async def send(self, deltas: list[Delta]) -> None:
        async with self.send_lock:
            for d in deltas:
                await self.ws.send_text(d.model_dump_json())

    async def error(self, reason: str) -> None:
        await self.send([Delta(type="error", session_id=self.id, reason=reason)])


def create_app(
    pipeline: Pipeline,
    audio: AudioSink | None = None,
    fixtures_dir: Path = Path("fixtures"),
    clips_dir: Path = Path("data/clips/cues"),
    speech: SpeechEngine | None = None,
) -> FastAPI:
    app = FastAPI(title="Miraaz")

    @app.get("/api/capabilities")
    async def capabilities() -> dict[str, bool]:
        return {"speech": speech is not None}

    @app.get("/api/sessions")
    async def list_sessions() -> list[SessionSummary]:
        return pipeline.list_sessions()

    @app.get("/api/sessions/{session_id}")
    async def get_session(session_id: str) -> dict[str, object]:
        try:
            state, history = pipeline.load(session_id)
        except KeyError:
            raise HTTPException(status_code=404, detail="session not found") from None
        origin = None
        if isinstance(pipeline, RealPipeline) and history:
            first = pipeline.store.get_utterance(history[0].utterance_id)
            if first:
                origin = first.origin
        return {
            "origin": origin,
            "state": state.model_dump(mode="json"),
            "history": [r.model_dump(mode="json") for r in history],
        }

    @app.api_route("/api/clips/{utterance_id}", methods=["GET", "HEAD"])
    async def get_clip(utterance_id: str) -> FileResponse:
        if not _SAFE_NAME.match(utterance_id):
            raise HTTPException(status_code=404, detail="clip not found")
        path = clips_dir / f"{utterance_id}.wav"
        if isinstance(pipeline, RealPipeline):
            utt = pipeline.store.get_utterance(utterance_id)
            if not utt:
                raise HTTPException(status_code=404, detail="clip not found")
            state = pipeline.store.load_state(utt.session_id)
            if not state.clips_allowed or not any(
                step.cue_utterance_id == utterance_id for step in state.steps
            ):
                raise HTTPException(status_code=404, detail="clip not found")
        if path.is_symlink() or not path.is_file():
            raise HTTPException(status_code=404, detail="clip not found")
        return FileResponse(path, media_type="audio/wav", headers={"Cache-Control": "no-store"})

    async def ticker(s: _Session) -> None:
        while not s.stopped:
            await asyncio.sleep(TICK_SECONDS)
            if s.stopped:
                break
            if s.paused:
                continue
            deltas = await pipeline.tick(s.id, s.now_ms(), s.last_speech_end_ms)
            if deltas:
                await s.send(deltas)

    def make_utterance(
        s: _Session, text: str, start_ms: int, origin: Literal["replay", "typed"], key: str
    ) -> Utterance:
        s.seq += 1
        return Utterance(
            id=f"{s.id}-u{s.seq}",
            session_id=s.id,
            seq=s.seq,
            text=text,
            start_ms=start_ms,
            end_ms=max(start_ms, s.now_ms()),
            source="cook",
            origin=origin,
            segment_key=key,
        )

    async def replay(s: _Session, fixture: str, speed: float) -> None:
        path = fixtures_dir / f"{fixture}.json"
        try:
            data = json.loads(await asyncio.to_thread(path.read_text, "utf-8"))
            lines = [ln for ln in data["lines"] if ln.get("source", "cook") == "cook"]
        except (OSError, ValueError, KeyError, TypeError):
            await s.error("fixture_not_found")
            return
        prev_t = 0
        for ln in lines:
            t_ms = int(ln.get("t_ms", prev_t))
            await asyncio.sleep(max(0, t_ms - prev_t) / 1000 / speed)
            prev_t = t_ms
            await s.resume_event.wait()
            if s.stopped:
                return
            key = f"replay-{ln.get('id', s.seq)}"
            utt = make_utterance(s, str(ln["text"]), s.now_ms(), "replay", key)
            s.last_speech_end_ms = s.now_ms()
            await s.send(await pipeline.handle_final(utt))
            s.last_speech_end_ms = s.now_ms()

    async def finish(s: _Session, drain: bool = False) -> None:
        if s.stopped:
            return
        s.stopped = True
        s.resume_event.set()
        for t in s.tasks:
            if t is not asyncio.current_task():
                t.cancel()
        for t in s.tasks:
            if t is not asyncio.current_task():
                with contextlib.suppress(asyncio.CancelledError, Exception):
                    await t
        if s.live:
            await s.live.close(drain)
        if audio is not None and s.mode == "live":
            audio.close(s.id)

    async def handle(s: _Session, msg: BaseModel, started: bool) -> bool:
        """Return True once a session has started."""
        if isinstance(msg, StartMsg):
            if started:
                await s.error("already_started")
                return True
            if msg.mode == "wav" and not speech:
                await s.error("speech_unavailable")
                return False
            s.id = uuid.uuid4().hex[:12]
            s.mode = msg.mode
            s.t0 = time.monotonic()
            state = await pipeline.start(s.id, msg.clips_allowed)
            await s.send([Delta(type="state", session_id=s.id, state=state)])
            if msg.mode in ("live", "wav") and speech:
                s.live = LiveSpeech(speech, s.id, pipeline, s.send,
                                    clips_dir if state.clips_allowed else None,
                                    replay=msg.mode == "wav")
            s.tasks.append(asyncio.create_task(ticker(s)))
            if msg.mode == "replay":
                s.tasks.append(asyncio.create_task(replay(s, msg.fixture, msg.speed)))
            return True
        if not started:
            await s.error("send_start_first")
            return False
        if s.stopped:
            await s.error("session_stopped")
        elif s.paused and isinstance(msg, (TextMsg, ConfirmMsg)):
            await s.error("session_paused")
        elif isinstance(msg, TextMsg):
            if s.mode != "typed":
                await s.error("text_only_in_typed_mode")
            else:
                utt = make_utterance(s, msg.text.strip(), s.now_ms(), "typed", f"typed-{s.seq + 1}")
                await s.send(await pipeline.handle_final(utt))
                s.last_speech_end_ms = s.now_ms()
        elif isinstance(msg, PauseMsg):
            if s.live and not s.paused:
                s.live.feed(b"")
                s.frame_seq = None
            s.paused = True
            s.resume_event.clear()
        elif isinstance(msg, ResumeMsg):
            s.paused = False
            s.last_speech_end_ms = s.now_ms()
            s.resume_event.set()
        elif isinstance(msg, ConfirmMsg):
            await s.send(await pipeline.confirm(s.id, msg.question_id, msg.accept))
        elif isinstance(msg, StopMsg):
            await finish(s, drain=True)
            state = await pipeline.stop(s.id)
            await s.send([Delta(type="state", session_id=s.id, state=state)])
        return True

    @app.websocket("/ws")
    async def ws_endpoint(ws: WebSocket) -> None:
        await ws.accept()
        s = _Session(ws)
        started = False
        try:
            while True:
                frame = await ws.receive()
                if frame["type"] == "websocket.disconnect":
                    break
                data = frame.get("bytes")
                if data is not None:
                    if started and not s.paused and not s.stopped and s.mode in ("live", "wav"):
                        if len(data) != FRAME_HEADER + 1024:
                            await s.error("invalid_audio_frame")
                            continue
                        seq = int.from_bytes(data[:FRAME_HEADER], "little")
                        if s.frame_seq is not None:
                            if seq == s.frame_seq:
                                continue
                            if seq != (s.frame_seq + 1) % (2**32):
                                await s.error("audio_gap_restart_session")
                                break
                        s.frame_seq = seq
                        if s.live:
                            if s.live.failed:
                                break
                            s.live.feed(data[FRAME_HEADER:])
                        elif audio is None:
                            if not s.notified_no_audio:
                                s.notified_no_audio = True
                                note = "Live speech is not connected yet."
                                await s.send([Delta(type="notice", session_id=s.id, text=note)])
                        else:
                            audio.feed(s.id, data[FRAME_HEADER:])
                    continue
                try:
                    msg = _CLIENT_MSG.validate_json(frame.get("text") or "")
                except ValidationError:
                    await s.error("invalid_message")
                    continue
                started = await handle(s, msg, started)
        except asyncio.QueueFull:
            await s.error("audio_overload_restart_session")
        except WebSocketDisconnect:
            pass
        finally:
            was_stopped = s.stopped
            await finish(s)
            if started and not was_stopped:
                with contextlib.suppress(Exception):
                    await pipeline.stop(s.id)
            with contextlib.suppress(RuntimeError, WebSocketDisconnect):
                await ws.close()

    if WEB_DIR.is_dir():
        app.mount("/", StaticFiles(directory=WEB_DIR, html=True), name="web")
    return app


def main() -> None:
    """Start on 127.0.0.1:8000. MIRAAZ_FAKE=1 serves the UI-only FakePipeline instead."""
    import os

    import uvicorn

    pipeline: Pipeline
    speech = None
    if os.environ.get("MIRAAZ_FAKE") == "1":
        from server.fake_pipeline import FakePipeline

        pipeline = FakePipeline()
    else:
        from server.store import Store

        data = Path(__file__).resolve().parent.parent / "data"
        data.mkdir(exist_ok=True)
        if os.environ.get("MIRAAZ_ASR") == "1":
            speech = SpeechEngine.local(data.parent / "models" / "faster-whisper-small")
        agent = None
        if os.environ.get("MIRAAZ_AGENT") == "1":
            from server.agent import LocalAgent

            agent = LocalAgent(port=int(os.environ.get("MIRAAZ_LLM_PORT", "8080")))
        if os.environ.get("MIRAAZ_WARMUP") == "1":
            from server.warmup import warmup

            print("Local warm-up (ms)", warmup(speech, agent), flush=True)
        pipeline = RealPipeline(Store(data / "miraaz.db"), agent)
    port = int(os.environ.get("MIRAAZ_PORT", "8000"))
    uvicorn.run(create_app(pipeline, speech=speech), host="127.0.0.1", port=port)


if __name__ == "__main__":
    main()
