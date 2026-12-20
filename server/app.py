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

from fastapi import FastAPI, HTTPException, Response, WebSocket, WebSocketDisconnect
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field, TypeAdapter, ValidationError

from server import covers, pdf, written
from server.asr import LiveSpeech, SpeechEngine
from server.contracts import AudioSink, Delta, Pipeline, Utterance
from server.imports import Imports
from server.local import LocalAccess
from server.pipeline import RealPipeline
from server.recordings import locate, reconcile
from server.runtime import household

log = logging.getLogger("miraaz.app")

WEB_DIR = Path(__file__).resolve().parent.parent / "web"
TICK_SECONDS = 0.5
FRAME_HEADER = 4  # uint32 little-endian sequence number before each PCM16 frame
_SAFE_NAME = re.compile(r"^[A-Za-z0-9_.-]{1,80}$")


class StartMsg(BaseModel):
    type: Literal["start"]
    clips_allowed: bool = Field(False, strict=True)
    mode: Literal["live", "replay", "typed", "wav"] = "live"
    consent: bool = Field(False, strict=True)
    dish: str | None = Field(None, max_length=100)
    language: Literal["hi", "en", "auto"] = "auto"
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


class PaintMsg(BaseModel):
    utterance_id: str = Field(max_length=80)
    ms: int = Field(ge=0, le=3600000)


class SaveMsg(BaseModel):
    revision: int = Field(ge=0)
    incomplete: bool = False


class LostMsg(BaseModel):
    type: Literal["device_lost", "buffer_full"]


class ChoiceMsg(BaseModel):
    type: Literal["choose"]
    question_id: str = Field(pattern=r"^q[0-9]{1,8}$")
    choice: str = Field(min_length=1, max_length=40)
    revision: int = Field(ge=0)


class ConfirmMsg(BaseModel):
    type: Literal["confirm"]
    question_id: str = Field(min_length=1, max_length=40)
    accept: bool


ClientMsg = Annotated[
    StartMsg | TextMsg | PauseMsg | ResumeMsg | StopMsg | ConfirmMsg | ChoiceMsg | LostMsg,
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
        self.paused_at = 0.0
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
    protected: bool = False,
) -> FastAPI:
    app = FastAPI(title="Miraaz")

    app.add_middleware(LocalAccess, protected=protected)
    active: dict[str, _Session] = {}
    real = pipeline if isinstance(pipeline, RealPipeline) else None
    imports = Imports(real, speech, clips_dir) if real else None
    if imports:
        app.include_router(imports.routes(lambda: bool(active)))
    if real:
        app.include_router(covers.routes(real.store))
        app.include_router(pdf.routes(real.store))
        app.include_router(written.routes(real.store))
        real.store.recover()
        reconcile(real.store, clips_dir)

    @app.get("/api/capabilities")
    async def capabilities() -> dict[str, bool]:
        return {"speech": speech is not None}

    @app.get("/readyz", include_in_schema=False)
    async def ready() -> Response:
        # Only status, never model details, session IDs or user content.
        if real is None or not await asyncio.to_thread(real.store.ready):
            return Response(status_code=503)
        check = getattr(real.agent, "ready", None)
        return Response(status_code=503 if check and not await check() else 204)

    @app.get("/api/health")
    async def health() -> dict[str, object]:
        check = getattr(real.agent, "ready", None) if real else None
        return {
            "agent_ready": await check() if check else None,
            "speech": speech.label if speech else None,
            "backend": "Mock" if not real else "Strands · local" if real.agent else "Rules",
            "active": bool(active) or bool(imports and imports.busy),
            "import_id": (imports.job.id if imports and imports.job and imports.busy
                          and not imports.receiving else None),
            "last_frame": next((s.frame_seq for s in active.values()), None),
            "backlog": sum(s.live.backlog for s in active.values() if s.live),
            "buffered_frames": sum(s.live.frames.qsize() for s in active.values() if s.live),
        }

    @app.get("/api/sessions")
    def list_sessions() -> list[dict[str, object]]:
        return [{**row.model_dump(), **(real.store.details(row.session_id) if real else {})}
                for row in pipeline.list_sessions()]

    @app.get("/api/sessions/{session_id}")
    def get_session(session_id: str) -> dict[str, object]:
        try:
            state, history = pipeline.load(session_id)
            info = real.store.details(session_id) if real else {}
            utterances = real.store.evidence(session_id) if real else []
        except KeyError:
            raise HTTPException(status_code=404, detail="session not found") from None
        evidence = []
        for u in utterances:
            clip = state.clips_allowed and locate(clips_dir, u.id, u.clip_path) is not None
            evidence.append({**u.model_dump(exclude={"clip_path"}), "clip": clip})
        return {
            **info, "origin": utterances[0].origin if utterances else None,
            "evidence": evidence, "attempts": real.store.attempts(session_id) if real else [],
            "state": state.model_dump(mode="json"),
            "history": [r.model_dump(mode="json") for r in history],
        }

    @app.post("/api/sessions/{session_id}/paint", status_code=204)
    def paint(session_id: str, event: PaintMsg) -> Response:
        if not real or not real.store.paint(session_id, event.utterance_id, event.ms):
            raise HTTPException(409, "Missing or duplicate measurement")
        return Response(status_code=204)

    @app.post("/api/sessions/{session_id}/resolve")
    async def resolve(session_id: str, command: ChoiceMsg) -> dict[str, object]:
        if not real:
            raise HTTPException(409, "Mock session")
        try:
            result = await real.choose(session_id, command.question_id, command.choice,
                                       command.revision, review=True)
        except KeyError:
            raise HTTPException(404, "Unknown recipe") from None
        if result[0].type == "rejected":
            raise HTTPException(409, result[0].reason)
        return {"revision": result[0].state.revision if result[0].state else command.revision}

    @app.post("/api/sessions/{session_id}/save")
    async def save(session_id: str, command: SaveMsg) -> dict[str, object]:
        if not real:
            raise HTTPException(409, "Mock session")
        try:
            return real.store.save_recipe(session_id, command.revision, command.incomplete)
        except KeyError:
            raise HTTPException(404, "Unknown recipe") from None
        except ValueError as exc:
            raise HTTPException(409, str(exc)) from None

    @app.delete("/api/sessions/{session_id}", status_code=204)
    async def delete(session_id: str, confirmed: Literal["true"]) -> Response:
        if not real:
            raise HTTPException(404, "Unknown recipe")
        if session_id in active or (imports and imports.busy and imports.job and
                                    imports.job.session_id == session_id):
            raise HTTPException(409, "Finish recording first.")
        try:
            real.store.details(session_id)
        except KeyError:
            raise HTTPException(404, "Unknown recipe") from None
        for u in real.store.evidence(session_id):
            path = locate(clips_dir, u.id, u.clip_path)
            if path:
                try:
                    path.unlink(missing_ok=True)
                except OSError:
                    raise HTTPException(409, "Stop playback and retry deletion.") from None
        real.store.purge(session_id)
        real.forget(session_id)
        return Response(status_code=204)

    @app.get("/api/sessions/{session_id}/clips/{utterance_id}")
    def scoped_clip(session_id: str, utterance_id: str) -> FileResponse:
        if not real or not (u := real.store.get_utterance(utterance_id)) or (
            u.session_id != session_id
        ):
            raise HTTPException(404, "Clip not found")
        return get_clip(utterance_id)

    @app.api_route("/api/clips/{utterance_id}", methods=["GET", "HEAD"])
    def get_clip(utterance_id: str) -> FileResponse:
        if not _SAFE_NAME.fullmatch(utterance_id):
            raise HTTPException(404, "Clip not found")
        path: Path | None = clips_dir / f"{utterance_id}.wav"
        if real:
            utt = real.store.get_utterance(utterance_id)
            if not utt or not real.store.load_state(utt.session_id).clips_allowed:
                raise HTTPException(404, "Clip not found")
            path = locate(clips_dir, utterance_id, utt.clip_path)
        if path is None or path.is_symlink() or not path.is_file():
            raise HTTPException(404, "Clip not found")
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
            if protected and not msg.consent:
                await s.error("consent_required")
                return False
            if (active and real) or (imports and imports.busy):
                await s.error("recording_in_progress")
                return False
            if (msg.mode == "wav" or (msg.mode == "live" and real and not audio)) and not speech:
                await s.error("speech_unavailable")
                return False
            s.id = uuid.uuid4().hex
            active[s.id] = s
            s.mode = msg.mode
            s.t0 = time.monotonic()
            state = await pipeline.start(s.id, msg.clips_allowed)
            if real:
                real.store.begin_capture(s.id, msg.mode)
                if msg.dish and msg.dish.strip():
                    state = real.title(s.id, msg.dish.strip())
            await s.send([Delta(type="state", session_id=s.id, state=state)])
            if msg.mode in ("live", "wav") and speech:
                s.live = LiveSpeech(speech, s.id, pipeline, s.send,
                                    clips_dir if state.clips_allowed else None,
                                    replay=msg.mode == "wav", language=msg.language)
            s.tasks.append(asyncio.create_task(ticker(s)))
            if msg.mode == "replay":
                s.tasks.append(asyncio.create_task(replay(s, msg.fixture, msg.speed)))
            return True
        if not started:
            await s.error("send_start_first")
            return False
        if s.stopped:
            await s.error("session_stopped")
        elif s.paused and isinstance(msg, (TextMsg, ConfirmMsg, ChoiceMsg)):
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
            if not s.paused:
                s.paused_at = time.monotonic()
            s.paused = True
            s.resume_event.clear()
        elif isinstance(msg, ResumeMsg):
            if s.paused:
                s.t0 += time.monotonic() - s.paused_at
            s.paused = False
            s.last_speech_end_ms = s.now_ms()
            s.resume_event.set()
        elif isinstance(msg, LostMsg) and real:
            real.store.incident(s.id, msg.type)
        elif isinstance(msg, ChoiceMsg) and real:
            await s.send(await real.choose(s.id, msg.question_id, msg.choice, msg.revision))
        elif isinstance(msg, ConfirmMsg):
            if protected:
                await s.error("revision_required")
            else:
                await s.send(await pipeline.confirm(s.id, msg.question_id, msg.accept))
        elif isinstance(msg, StopMsg):
            await finish(s, drain=True)
            state = await pipeline.stop(s.id)
            if real and not state.steps:
                real.store.incident(s.id, "noMethod")
            active.pop(s.id, None)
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
                            if real:
                                real.store.incident(s.id, "missing_audio")
                            await s.error("invalid_audio_frame")
                            continue
                        seq = int.from_bytes(data[:FRAME_HEADER], "little")
                        if s.frame_seq is not None:
                            if seq == s.frame_seq:
                                continue
                            if seq != (s.frame_seq + 1) % (2**32):
                                if real:
                                    real.store.incident(s.id, "missing_audio",
                                                        (s.frame_seq + 1) * 512, seq * 512)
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
            if real:
                real.store.incident(s.id, "buffer_full", (s.frame_seq or 0) * 512)
            await s.error("audio_overload_restart_session")
        except WebSocketDisconnect:
            pass
        finally:
            was_stopped = s.stopped
            await finish(s)
            if started and not was_stopped:
                if real:
                    real.store.incident(s.id, "connection_lost")
                with contextlib.suppress(Exception):
                    await pipeline.stop(s.id)
            active.pop(s.id, None)
            if real and started:
                real.forget(s.id)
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

        root = Path(__file__).resolve().parent.parent
        data = Path(os.environ.get("MIRAAZ_DATA", root / "data"))
        data.mkdir(mode=0o700, parents=True, exist_ok=True)
        if os.environ.get("MIRAAZ_ASR") == "1":
            default = root / "models" / "faster-whisper-small"
            speech = SpeechEngine.local(Path(os.environ.get("MIRAAZ_WHISPER_DIR", default)))
        agent = None
        if os.environ.get("MIRAAZ_AGENT") == "1":
            from server.agent import LocalAgent

            agent = LocalAgent(port=int(os.environ.get("MIRAAZ_LLM_PORT", "8080")))
        if os.environ.get("MIRAAZ_WARMUP") == "1":
            from server.warmup import warmup

            print("Local warm-up (ms)", warmup(speech, agent), flush=True)
        with household(data), contextlib.closing(Store(data / "miraaz.db")) as store:
            pipeline = RealPipeline(store, agent)
            app = create_app(pipeline, speech=speech, protected=True,
                             fixtures_dir=root / "fixtures", clips_dir=data / "clips/cues")
            uvicorn.run(app, host="127.0.0.1", port=int(os.environ.get("MIRAAZ_PORT", "8000")),
                        access_log=False, proxy_headers=False, ws_max_size=65536)
        return
    port = int(os.environ.get("MIRAAZ_PORT", "8000"))
    uvicorn.run(create_app(pipeline, speech=speech, protected=True),
                host="127.0.0.1", port=port, access_log=False)


if __name__ == "__main__":
    main()
