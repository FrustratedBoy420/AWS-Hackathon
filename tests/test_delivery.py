"""Acceptance checks for the review, evidence and recovery paths."""
import asyncio
from collections.abc import Coroutine
from pathlib import Path
from typing import Any

import pytest
from fastapi.testclient import TestClient

from server.app import create_app
from server.pipeline import RealPipeline
from server.store import Store
from tests.test_pipeline import utt


def run[T](coro: Coroutine[Any, Any, T]) -> T:
    return asyncio.run(coro)


def session(*lines: str) -> RealPipeline:
    pipe = RealPipeline(Store(":memory:"))
    run(pipe.start("s", False))
    for i, line in enumerate(lines):
        run(pipe.handle_final(utt("s", f"u{i}", line)))
    return pipe


def test_spoken_measure_without_verb_and_reversal() -> None:
    pipe = session("Ek kilo gajar", "Do chamach ghee", "Ab gajar daal ke bhuno.",
                   "Jo ghee pehle daala tha woh do nahi dhai chamach tha.",
                   "Nahi, do hi chamach tha ghee.")
    state, history = pipe.load("s")
    assert [(s.ingredient, s.qty) for s in state.steps] == [
        ("gajar", 1), ("ghee", 2), ("gajar", None)]
    assert [(r.old_value, r.new_value) for r in history if r.field == "qty"] == [(2, 2.5), (2.5, 2)]


def test_unclear_cue_needs_explicit_confirmation() -> None:
    pipe = session("Ab gajar daal ke bhuno.", "Ab doodh daalo.")
    run(pipe.tick("s", 4500, 1000))
    result = run(pipe.handle_final(utt("s", "candidate", "Bas itna sa.")))
    state = pipe.load("s")[0]
    assert state.steps[-1].cue_text is None
    assert result[-1].question.pending_proposal_json
    run(pipe.confirm("s", "q1", True))
    assert pipe.load("s")[0].steps[-1].cue_text == "Bas itna sa."
    assert run(pipe.confirm("s", "q1", True))[0].type == "rejected"


def test_unrelated_action_is_not_a_cue() -> None:
    pipe = session("Ab gajar daal ke bhuno.", "Ab doodh daalo.")
    run(pipe.tick("s", 4500, 1000))
    run(pipe.handle_final(utt("s", "oil", "Ab tel daalo.")))
    state = pipe.load("s")[0]
    assert state.steps[-1].ingredient == "tel"
    assert state.steps[1].cue_text is None
    assert state.questions[0].status == "asked"


def test_choose_target_preserves_original_evidence() -> None:
    pipe = session("Do chamach ghee daala.", "Ab gajar daal ke bhuno.",
                   "Do chamach ghee daala.", "Ghee do nahi dhai chamach tha.")
    run(pipe.tick("s", 4500, 1000))
    bad = run(pipe.choose("s", "q1", "s2", 4))
    assert bad[0].type == "rejected"
    run(pipe.choose("s", "q1", "s1", 4))
    state, history = pipe.load("s")
    assert [s.qty for s in state.steps] == [2.5, None, 2]
    assert history[-1].utterance_id == "u3"


def test_review_save_retry_and_delete(tmp_path: Path) -> None:
    store = Store(tmp_path / "recipes.db")
    pipe = RealPipeline(store)
    with TestClient(create_app(pipe, clips_dir=tmp_path)) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "typed"})
            sid = ws.receive_json()["session_id"]
            ws.send_json({"type": "text", "text": "Do chamach ghee daala."})
            ws.receive_json()
            ws.receive_json()
            ws.send_json({"type": "stop"})
            ws.receive_json()
        path = "/api/sessions/" + sid
        data = client.get(path).json()
        assert data["status"] == "review"
        assert data["evidence"][0]["text"] == "Do chamach ghee daala."
        assert client.post(path + "/save", json={"revision": 0}).status_code == 409
        for _ in range(2):
            assert client.post(path + "/save", json={"revision": 1}).json()["status"] == "saved"
        assert client.delete(path).status_code == 422
        assert client.delete(path + "?confirmed=true").status_code == 204
        assert client.get(path).status_code == 404
        assert store.get_utterance(f"{sid}-u1") is None
        assert store.history(sid) == []


def test_crash_before_stop_is_incomplete(tmp_path: Path) -> None:
    path = tmp_path / "recipes.db"
    store = Store(path)
    pipe = RealPipeline(store)
    run(pipe.start("s", False))
    run(pipe.handle_final(utt("s", "u1", "Do chamach ghee daala.")))
    store.close()
    recovered = Store(path)
    with TestClient(create_app(RealPipeline(recovered), clips_dir=tmp_path)) as client:
        data = client.get("/api/sessions/s").json()
        assert data["status"] == "incomplete"
        assert data["state"]["steps"][0]["qty"] == 2
        assert client.post("/api/sessions/s/save", json={"revision": 1}).status_code == 409
        assert client.post("/api/sessions/s/save",
                           json={"revision": 1, "incomplete": True}).status_code == 200


def test_failed_projection_rolls_back(monkeypatch: pytest.MonkeyPatch) -> None:
    pipe = session("Do chamach ghee daala.")
    before = pipe.load("s")

    def fail(*args: object) -> None:
        raise RuntimeError("simulated disk fault")

    monkeypatch.setattr(pipe.store, "_write_state", fail)
    with pytest.raises(RuntimeError):
        run(pipe.handle_final(utt("s", "u2", "Nahi dhai chamach.")))
    assert pipe.load("s") == before


def test_review_resolves_only_pending_choices_then_locks_on_save(tmp_path: Path) -> None:
    pipe = session("Do chamach ghee daala.", "Ab gajar daal ke bhuno.",
                   "Do chamach ghee daala.", "Ghee do nahi dhai chamach tha.")
    run(pipe.stop("s"))
    route = "/api/sessions/s"
    with TestClient(create_app(pipe, clips_dir=tmp_path)) as client:
        assert client.get(route).json()["status"] == "incomplete"
        choice = dict(type="choose", choice="s1", question_id="q1", revision=4)
        for invalid in (dict(revision=3), dict(choice="s2"), dict(question_id="q2")):
            assert client.post(route + "/resolve", json=choice | invalid).status_code == 409
        assert client.post(route + "/resolve", json=choice).json() == {"revision": 5}
        state = pipe.load("s")[0]
        assert state.stopped and state.questions[0].status == "answered"
        assert [s.qty for s in state.steps] == [2.5, None, 2]
        assert state == pipe.store.replay("s")
        assert client.post(route + "/save", json={"revision": 5}).json()["status"] == "saved"
        choice.update(revision=5)
        assert client.post(route + "/resolve", json=choice).status_code == 409


def test_timeout_cannot_be_accepted_later() -> None:
    pipe = session("Ab gajar daal ke bhuno.", "Ab doodh daalo.")
    run(pipe.tick("s", 4500, 1000))
    run(pipe.handle_final(utt("s", "candidate", "Bas itna sa.")))
    run(pipe.tick("s", 35000, 1000))
    state = run(pipe.stop("s"))
    result = run(pipe.choose("s", "q1", "confirm", state.revision, review=True))
    assert result[0].type == "rejected"
    assert pipe.store.replay("s") == state
    assert state.steps[-1].cue_text is None


def test_stale_writer_does_not_roll_back_newer_recipe() -> None:
    pipe = session("Do chamach ghee daala.")
    other = RealPipeline(pipe.store)
    run(other.handle_final(utt("s", "latest", "Ab gajar daal ke bhuno.")))
    res = run(pipe.handle_final(utt("s", "stale", "Nahi, dhai chamach.")))
    assert res[-1].reason == "stale_revision"
    state = pipe.store.replay("s")
    assert state == pipe.load("s")[0]
    assert state.steps[0].qty == 2 and state.steps[1].ingredient == "gajar"
    assert state.pending_utterance_ids == ["stale"]


def test_named_incompatible_unit_cannot_change_a_measure() -> None:
    pipe = session("Do chamach ghee daala.", "Ghee do nahi, dhai kilo tha.")
    state = pipe.load("s")[0]
    assert (state.steps[0].qty, state.steps[0].unit) == (2, "chamach")
    assert state.questions and not state.questions[0].options


def test_browser_boundary_and_consent(tmp_path: Path) -> None:
    from starlette.websockets import WebSocketDisconnect

    pipe = RealPipeline(Store(":memory:"))
    app = create_app(pipe, protected=True, clips_dir=tmp_path)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        assert client.get("/api/sessions").status_code == 403
        assert client.get("/", headers={"Host": "other.invalid"}).status_code == 403
        assert client.get("/").status_code == 200
        headers = {"Origin": "http://other.invalid"}
        assert client.get("/api/sessions", headers=headers).status_code == 403
        with pytest.raises(WebSocketDisconnect), client.websocket_connect(
            "ws://127.0.0.1/ws", headers=headers
        ):
            pytest.fail("Cross origin socket")
        with client.websocket_connect("ws://127.0.0.1/ws") as ws:
            ws.send_json({"type": "start", "mode": "typed"})
            assert ws.receive_json()["reason"] == "consent_required"
            assert client.get("/api/sessions").json() == []


@pytest.mark.parametrize("allowed", [True, False])
def test_all_evidence_survives_restart_then_purges(tmp_path: Path, allowed: bool) -> None:
    from server.asr import SpeechEngine

    lines = iter(["Do chamach ghee daala.", "Ab gajar daal ke bhuno.",
                  "Jo ghee pehle daala tha woh do nahi dhai chamach tha."])
    engine = SpeechEngine(lambda _: (next(lines), "hi"), lambda: lambda b: any(b))
    db = tmp_path / "recipe.db"
    store = Store(db)
    with TestClient(create_app(RealPipeline(store), speech=engine, clips_dir=tmp_path)) as c:
        with c.websocket_connect("/ws") as ws:
            ws.send_json(dict(type="start", mode="live", clips_allowed=allowed))
            sid = ws.receive_json()["session_id"]
            for i in range(3):
                for j in range(16):
                    pcm = bytes([i+1]) * 1024 if j == 0 else bytes(1024)
                    ws.send_bytes((i * 16 + j).to_bytes(4, "little") + pcm)
            ws.send_json({"type": "stop"})
            while not (ws.receive_json().get("state") or {}).get("stopped"):
                pass
        route = "/api/sessions/" + sid
        before = c.get(route).json()
        assert before["state"]["steps"][0]["qty"] == 2.5
        assert all("queue_ms" in attempt for attempt in before["attempts"])
        assert c.post(route + "/save", json={"revision": 3}).status_code == 200
    store.close()
    reopened = Store(db)
    with TestClient(create_app(RealPipeline(reopened), clips_dir=tmp_path)) as c:
        data = c.get(route).json()
        assert data["status"] == "saved"
        assert data["evidence"] == before["evidence"]
        assert reopened.replay(sid) == reopened.load_state(sid)
        assert len(list(tmp_path.rglob("*.wav"))) == (3 if allowed else 0)
        for i, item in enumerate(data["evidence"]):
            path = "/clips/" + item["id"]
            assert c.get("/api/sessions/another" + path).status_code == 404
            resp = c.get(route + path, headers={"range": "bytes=44-47"})
            assert resp.status_code == (206 if allowed else 404)
            if allowed:
                assert resp.content == bytes([i+1]) * 4
        assert c.delete(route + "?confirmed=true").status_code == 204
        assert not list(tmp_path.rglob("*.wav"))
        assert not reopened.history(sid) and not reopened.attempts(sid)
        with pytest.raises(KeyError):
            reopened.replay(sid)
    reopened.close()


def test_clip_write_failure_and_device_loss_preserve_text(tmp_path: Path,
                                                           monkeypatch: pytest.MonkeyPatch) -> None:
    from server.asr import SpeechEngine

    def fail(path: Path, pcm: bytes) -> None:
        raise OSError("simulated disk full")

    monkeypatch.setattr("server.asr.write_clip", fail)
    engine = SpeechEngine(lambda _: ("Do chamach ghee daala.", "hi"), lambda: lambda b: True)
    pipe = RealPipeline(Store(":memory:"))
    with TestClient(create_app(pipe, speech=engine, clips_dir=tmp_path)) as c:
        with c.websocket_connect("/ws") as ws:
            ws.send_json(dict(type="start", mode="live", clips_allowed=True))
            sid = ws.receive_json()["session_id"]
            ws.send_bytes(bytes(4) + b"\x01" * 1024)
            ws.send_json({"type": "device_lost"})
            ws.send_json({"type": "stop"})
            while not (ws.receive_json().get("state") or {}).get("stopped"):
                pass
        data = c.get("/api/sessions/" + sid).json()
        assert data["status"] == "incomplete"
        assert {gap["reason"] for gap in data["gaps"]} == {"device_lost", "clip_unavailable"}
        assert data["state"]["steps"][0]["qty"] == 2
        assert not data["evidence"][0]["clip"] and not list(tmp_path.rglob("*.wav"))


def test_explicit_skip_leaves_cue_unanswered_without_reprompt() -> None:
    pipe = session("Ab gajar daal ke bhuno.", "Ab doodh daalo.")
    run(pipe.tick("s", 4500, 1000))
    run(pipe.handle_final(utt("s", "skipping", "Nothing else.")))
    assert not run(pipe.tick("s", 10000, 5000))
    state = run(pipe.stop("s"))
    assert state.questions[0].status == "skipped"
    assert state.steps[-1].cue_text is None
    assert pipe.store.replay("s") == state


def test_stale_snapshot_cannot_overwrite_recipe() -> None:
    pipe = session("Do chamach ghee daala.")
    old = pipe.load("s")[0]
    run(pipe.handle_final(utt("s", "latest", "Ab gajar daal ke bhuno.")))
    with pytest.raises(ValueError, match="Stale"):
        pipe.store.save_state(old)
    assert len(pipe.store.replay("s").steps) == 2
