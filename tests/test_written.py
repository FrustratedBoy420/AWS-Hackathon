"""User edits become independent, reviewable steps with no recorded voice."""
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from server.app import create_app
from server.pipeline import RealPipeline
from server.store import Store
from server.written import WrittenRecipe, build_draft

CARD = {"title": "My rice", "steps": [
    {"ingredient": "rice", "amount": "2 small bowls", "method": "Soak rice."},
    {"method": "Drain it.", "cue": "When the grains turn white."},
], "incomplete": True}


def test_manual_review_keeps_literal_words_and_survives_restart(tmp_path: Path) -> None:
    db = tmp_path / "recipe.db"
    store = Store(db)
    with TestClient(create_app(RealPipeline(store), clips_dir=tmp_path)) as client:
        response = client.post("/api/written", json=CARD)
        assert response.status_code == 201, response.text
        sid = response.json()["session_id"]
        url = "/api/sessions/" + sid
        draft = client.get(url).json()
        assert draft["mode"] == "written" and draft["status"] == "incomplete"
        assert not draft["state"]["clips_allowed"] and not draft["attempts"]
        assert all(item["origin"] == "typed" and not item["clip"] for item in draft["evidence"])
        first, second = draft["state"]["steps"]
        assert first["amount_text"] == "2 small bowls" and first["qty"] is None
        assert second["action"] == "Drain it." and not second["ingredient"]
        assert second["cue_utterance_id"] == draft["evidence"][2]["id"]
        assert store.replay(sid) == store.load_state(sid)
        assert client.post(url + "/save", json={"revision": 3}).status_code == 409
        assert client.post(url + "/save", json={"revision": 3, "incomplete": True}).is_success
        saved = client.get(url).json()
    store.close()
    store = Store(db)
    with TestClient(create_app(RealPipeline(store), clips_dir=tmp_path)) as client:
        assert client.get(url).json() == saved
        doc = PdfReader(BytesIO(client.get(url + "/recipe.pdf").content))
        text = doc.pages[0].extract_text()
        assert "Soak rice. · 2 small bowls" in text and "Soak rice. rice" not in text
        assert "When the grains turn white." in text and "Incomplete" in text
        assert client.delete(url + "?confirmed=true").status_code == 204
        assert not store.evidence(sid) and not store.history(sid)
        with pytest.raises(KeyError):
            store.replay(sid)
    store.close()


@pytest.mark.parametrize("invalid", [
    {"title": " "}, {"steps": []}, {"steps": [{"method": "  "}]},
    {"steps": [{"method": "Cook", "amount": "three"}]},
    {"steps": [{"method": "Cook", "clip": True}]},
    {"steps": [{"method": "a" * 1001}]}, {"steps": [{"method": "Cook"}] * 101},
    {"incomplete": "no"}, {"clips_allowed": True},
])
def test_invalid_manual_input_writes_nothing(tmp_path: Path, invalid: dict) -> None:
    with TestClient(create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path)) as client:
        assert client.post("/api/written", json=CARD | invalid).status_code == 422
        assert client.get("/api/sessions").json() == []


def test_manual_write_rolls_back() -> None:
    store = Store(":memory:")
    state, evidence = build_draft("s", WrittenRecipe.model_validate(CARD))
    with pytest.raises(ValueError, match="Invalid written evidence"):
        store.create_written(state, [*evidence, evidence[1]], False)
    assert not store.list_sessions() and not store.evidence("s")
    assert not store.history("s")


def test_empty_capture_needs_review(tmp_path: Path) -> None:
    with TestClient(create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path)) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "typed", "dish": "  Khichdi  "})
            data = ws.receive_json()
            assert data["state"]["dish"] == "Khichdi"
            ws.send_json({"type": "stop"})
            ws.receive_json()
        path = "/api/sessions/" + data["session_id"]
        assert client.get(path).json()["status"] == "incomplete"
        assert client.post(path + "/save", json={"revision": 0}).status_code == 409
