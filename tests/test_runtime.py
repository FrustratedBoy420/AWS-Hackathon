"""Deployment checks. All model outputs in this file are simulated."""
import asyncio
import json
import sqlite3
from contextlib import closing
from pathlib import Path
from unittest.mock import patch

import httpx
import pytest
from fastapi.testclient import TestClient

from server.agent import LocalAgent
from server.app import create_app
from server.asr import SpeechEngine
from server.pipeline import RealPipeline
from server.preflight import check_recipe
from server.runtime import household
from server.store import Store


def test_ready_has_no_private_fields(tmp_path: Path) -> None:
    store = Store(":memory:")
    app = create_app(RealPipeline(store), protected=True, clips_dir=tmp_path)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        response = client.get("/readyz")
        assert response.status_code == 204 and not response.content
        assert not response.cookies
        assert client.get("/api/health").status_code == 403
        assert client.get("/readyz", headers={"Origin": "https://example.org"}).status_code == 403
        store.close()
        assert client.get("/readyz").status_code == 503


def test_household_excludes_a_second_process_and_releases(tmp_path: Path) -> None:
    with household(tmp_path), pytest.raises(RuntimeError, match="lock"), household(tmp_path):
        pytest.fail("Concurrent ownership")
    with household(tmp_path):
        result = asyncio.run(check_recipe(tmp_path, None))
        assert result == {"steps": 3, "correction": "rules", "pdfs": 3}
    assert list(tmp_path.iterdir()) == [tmp_path / "owner.db"]


def test_downgrade_refuses_future_schema(tmp_path: Path) -> None:
    path = tmp_path / "miraaz.db"
    with closing(sqlite3.connect(path)) as conn:
        conn.execute("PRAGMA user_version=2")
    with pytest.raises(RuntimeError, match="newer"):
        Store(path)
    with closing(sqlite3.connect(path)) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == 2


def test_release_checks_the_actual_agent_trace(tmp_path: Path) -> None:
    proposals = iter([
        dict(op="no_change", reason="dish"),
        dict(op="add", ingredient="ghee", action="daalna", amount_text="Do",
             unit="chamach", phase="completed"),
        dict(op="add", ingredient="gajar", action="bhuno", phase="instruction"),
        dict(op="correct", entry_id="e1", amount_text="dhai", unit="chamach"),
        dict(op="add", ingredient="doodh", action="daalo", phase="instruction"),
        dict(op="answer", question_id="q1"),
    ])
    turns = []

    async def respond(client: httpx.AsyncClient, request: httpx.Request, **kw: object
                      ) -> httpx.Response:
        data = json.loads(request.content)
        content = data["messages"][-1]["content"]
        if isinstance(content, list):
            content = content[0]["text"]
        sentence = json.loads(content)["sentence"]
        turns.append(sentence)
        proposal = next(proposals)
        if proposal["op"] == "answer":
            proposal["cue_text"] = sentence
        text = json.dumps({**proposal, "quote": sentence})
        chunks = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": text},
                                "finish_reason": None}]},
                  {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}]
        body = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
        return httpx.Response(200, text=body, request=request)

    with patch.object(httpx.AsyncClient, "send", respond):
        assert asyncio.run(check_recipe(tmp_path, LocalAgent()))["correction"] == "agent"
    assert len(turns) == 6


def test_preflight_stops_on_invalid_proposal(tmp_path: Path) -> None:
    with pytest.raises(RuntimeError, match="needs review"):
        asyncio.run(check_recipe(tmp_path, lambda *_: "{}"))
    assert not list(tmp_path.iterdir())


def test_explicit_recording_language_survives_flush(tmp_path: Path) -> None:
    calls = []

    def decode(pcm: bytes, language: str) -> tuple[str, str]:
        calls.append((len(pcm), language))
        return "Add milk.", language

    engine = SpeechEngine(lambda _: pytest.fail("language ignored"), lambda: lambda _: True,
                          transcribe_file=decode)
    app = create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path, speech=engine)
    with TestClient(app) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "live", "language": "en"})
        ws.receive_json()
        for i in range(8):
            ws.send_bytes(i.to_bytes(4, "little") + bytes(1024))
        ws.send_json({"type": "stop"})
        assert ws.receive_json()["utterance"]["lang"] == "en"
        assert ws.receive_json()["state"]["steps"][0]["ingredient"] == "doodh"
        assert ws.receive_json()["state"]["stopped"]
    assert calls == [(8192, "en")]


def test_check_reports_guard_failure_without_leaking_input(tmp_path: Path) -> None:
    def wrong_phase(state, utt):
        if utt.seq == 0:
            return json.dumps(dict(op="no_change", quote=utt.text, reason="title"))
        return json.dumps(dict(op="add", quote=utt.text, ingredient="ghee",
                               action="daala", amount_text="Do", unit="chamach",
                               phase="planned"))

    with pytest.raises(RuntimeError) as err:
        asyncio.run(check_recipe(tmp_path, wrong_phase))
    assert str(err.value) == "Demo statement 2 needs review (guard_disagreement: phase)."
    assert not list(tmp_path.iterdir())
