"""Combined WebSocket test with simulated recognition and simulated agent proposals."""
import json
from pathlib import Path

from fastapi.testclient import TestClient

from server.app import create_app
from server.asr import SpeechEngine
from server.contracts import SessionState, Utterance
from server.pipeline import RealPipeline
from server.store import Store
from tests.harness import load


def test_audio_to_guarded_history_and_cue_after_restart(tmp_path: Path) -> None:
    texts = iter(line["text"] for line in load("halwa.json")["lines"] if line["source"] == "cook")
    proposals = iter([
        dict(op="no_change", reason="dish"),
        dict(op="add", ingredient="ghee", action="daalna", amount_text="Do",
             unit="chamach", phase="completed"),
        dict(op="add", ingredient="gajar", action="bhuno", phase="instruction"),
        dict(op="correct", entry_id="e1", amount_text="dhai", unit="chamach"),
        dict(op="add", ingredient="doodh", action="daalo", phase="instruction"),
        dict(op="answer", question_id="q1"),
    ])

    def propose(state: SessionState, utt: Utterance) -> str:
        proposal = next(proposals)
        if proposal["op"] == "answer":
            proposal["cue_text"] = utt.text
        return json.dumps({**proposal, "quote": utt.text})

    db = tmp_path / "miraaz.db"
    store = Store(db)
    pipeline = RealPipeline(store, propose)
    engine = SpeechEngine(lambda pcm: (next(texts), "hi"), lambda: lambda b: any(b))
    with TestClient(create_app(pipeline, speech=engine, clips_dir=tmp_path)) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "wav", "clips_allowed": True})
            sid = ws.receive_json()["session_id"]
            for i in range(6):
                for j in range(23):
                    frame = bytes([1 if j < 8 else 0]) * 1024
                    ws.send_bytes((i * 23 + j).to_bytes(4, "little") + frame)
                assert ws.receive_json()["type"] == "utterance"
                result = ws.receive_json()
                assert result["type"] == "state", result["reason"]
                if i == 3:
                    trace = result["trace"]
                    assert json.loads(trace["agent_raw"])["entry_id"] == "e1"
                    assert trace["validation"] == "accepted"
                    assert trace["decided_by"] == "agent"
                    assert "asr_ms" in trace and "agent_ms" in trace
                if i == 4:
                    question = ws.receive_json()
                    assert question["type"] == "question"
                    assert question["question"]["status"] == "asked"
            ws.send_json({"type": "stop"})
            assert ws.receive_json()["state"]["stopped"]
    store.close()
    reopened = Store(db)
    with TestClient(create_app(RealPipeline(reopened), clips_dir=tmp_path)) as client:
        body = client.get(f"/api/sessions/{sid}").json()
        assert body["origin"] == "replay"
        steps = body["state"]["steps"]
        assert [(s["ingredient"], s["qty"]) for s in steps] == [
            ("ghee", 2.5), ("gajar", None), ("doodh", None)]
        changes = [r for r in body["history"] if r["field"] == "qty"]
        assert [(r["old_value"], r["new_value"], r["step_id"]) for r in changes] == [(2, 2.5, "s1")]
        assert "paani wapas" in steps[2]["cue_text"]
        clip = client.get("/api/clips/" + steps[2]["cue_utterance_id"])
        assert clip.content.startswith(b"RIFF")
    reopened.close()
