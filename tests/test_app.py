from __future__ import annotations

import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app
from server.fake_pipeline import FakePipeline

ROOT = Path(__file__).resolve().parent.parent
FIXTURES = ROOT / "fixtures"


def _client(tmp_path: Path) -> TestClient:
    return TestClient(create_app(FakePipeline(), fixtures_dir=FIXTURES, clips_dir=tmp_path))


def _next_state(ws: object) -> dict[str, object]:
    for _ in range(50):
        msg = ws.receive_json()  # type: ignore[attr-defined]
        if msg["type"] == "state":
            return dict(msg)
    raise AssertionError("no state delta")


def test_typed_line_adds_step(tmp_path: Path) -> None:
    with _client(tmp_path) as c, c.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "typed", "clips_allowed": False})
        first = _next_state(ws)
        assert first["state"]["steps"] == []  # type: ignore[index]
        ws.send_json({"type": "text", "text": "Do chamach ghee daala."})
        second = _next_state(ws)
        assert len(second["state"]["steps"]) == 1  # type: ignore[index]
        assert second["trace"] == {"decided_by": "fake"}


def test_invalid_message_keeps_socket(tmp_path: Path) -> None:
    with _client(tmp_path) as c, c.websocket_connect("/ws") as ws:
        ws.send_text("not json")
        assert ws.receive_json()["type"] == "error"
        ws.send_json({"type": "explode"})
        assert ws.receive_json()["type"] == "error"
        ws.send_json({"type": "start", "mode": "typed"})
        assert _next_state(ws)["type"] == "state"


def test_replay_delivers_cook_lines(tmp_path: Path) -> None:
    import json

    lines = json.loads((FIXTURES / "halwa.json").read_text("utf-8"))["lines"]
    cook = [ln for ln in lines if ln.get("source", "cook") == "cook"]
    assert len(cook) < len(lines)
    with _client(tmp_path) as c, c.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "replay", "speed": 1000})
        last = _next_state(ws)
        while len(last["state"]["steps"]) < len(cook):  # type: ignore[index]
            last = _next_state(ws)
        assert len(last["state"]["steps"]) == len(cook)  # type: ignore[index]


def test_rest_sessions(tmp_path: Path) -> None:
    with _client(tmp_path) as c:
        with c.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "typed"})
            sid = _next_state(ws)["session_id"]
            ws.send_json({"type": "text", "text": "ghee"})
            _next_state(ws)
        rows = c.get("/api/sessions").json()
        assert [r["session_id"] for r in rows] == [sid]
        body = c.get(f"/api/sessions/{sid}").json()
        assert len(body["state"]["steps"]) == 1
        assert len(body["history"]) == 1
        assert c.get("/api/sessions/nope").status_code == 404


def test_missing_clip_404(tmp_path: Path) -> None:
    with _client(tmp_path) as c:
        assert c.get("/api/clips/missing").status_code == 404
        (tmp_path / "u1.wav").write_bytes(b"RIFF")
        assert c.get("/api/clips/u1").headers["content-type"] == "audio/wav"


def test_index_page(tmp_path: Path) -> None:
    with _client(tmp_path) as c:
        r = c.get("/")
        assert r.status_code == 200
        assert "Miraaz" in r.text


def test_live_without_audio_sends_one_notice(tmp_path: Path) -> None:
    with _client(tmp_path) as c, c.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "live"})
        _next_state(ws)
        ws.send_bytes(b"\x00\x00\x00\x00" + b"\x00" * 1024)
        ws.send_bytes(b"\x01\x00\x00\x00" + b"\x00" * 1024)
        assert ws.receive_json()["type"] == "notice"


class _Sink:
    def __init__(self) -> None:
        self.frames: list[bytes] = []

    def feed(self, session_id: str, pcm16: bytes) -> None:
        self.frames.append(pcm16)

    def close(self, session_id: str) -> None:
        pass


def test_live_frames_strip_sequence_header(tmp_path: Path) -> None:
    sink = _Sink()
    app = create_app(FakePipeline(), audio=sink, fixtures_dir=FIXTURES, clips_dir=tmp_path)
    pcm = b"\x01\x02" * 512
    with TestClient(app) as c, c.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "live"})
        _next_state(ws)
        ws.send_bytes((7).to_bytes(4, "little") + pcm)
        ws.send_json({"type": "pause"})
        ws.send_json({"type": "resume"})
        ws.send_json({"type": "text", "text": "x"})
        assert ws.receive_json()["type"] == "error"
    assert sink.frames == [pcm]


def test_server_runs_and_serves_index() -> None:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    code = (
        "import uvicorn;from server.app import create_app;"
        "from server.fake_pipeline import FakePipeline;"
        f"uvicorn.run(create_app(FakePipeline()),host='127.0.0.1',port={port},log_level='warning')"
    )
    proc = subprocess.Popen([sys.executable, "-c", code], cwd=ROOT)  # noqa: S603
    try:
        status = 0
        for _ in range(50):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{port}/", timeout=1) as r:  # noqa: S310
                    status = r.status
                break
            except OSError:
                time.sleep(0.2)
        assert status == 200
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def test_pause_blocks_typed_updates_until_resume(tmp_path: Path) -> None:
    with _client(tmp_path) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "typed"})
        _next_state(ws)
        ws.send_json({"type": "pause"})
        ws.send_json({"type": "text", "text": "Do chamach ghee daala."})
        assert ws.receive_json()["reason"] == "session_paused"
        ws.send_json({"type": "resume"})
        ws.send_json({"type": "text", "text": "Do chamach ghee daala."})
        assert len(_next_state(ws)["state"]["steps"]) == 1  # type: ignore[index]
