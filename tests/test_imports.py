"""Audio uploads run the normal pipeline. Only the recognizer and VAD intervals are stubbed."""
import io
import threading
import time
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server import imports
from server.app import create_app
from server.asr import SpeechEngine
from server.pipeline import RealPipeline
from server.store import Store

CONSENT = {"consent": "yes"}


def recording() -> bytes:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as writer:
        writer.setparams((2, 2, 44100, 0, "NONE", ""))
        writer.writeframes(b"\x00\x00" * 44100 * 2)
    return buf.getvalue()


def wait_for(client: TestClient, key: str) -> dict:
    for _ in range(500):
        response = client.get("/api/imports/" + key)
        assert response.status_code == 200
        if response.json()["stage"] in {"failed", "done", "cancelled"}:
            return response.json()
        time.sleep(0.01)
    pytest.fail("Import did not finish")


def test_reject_bad_input_and_silence(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    engine = SpeechEngine(lambda pcm: pytest.fail("No speech in this file"))
    app = create_app(RealPipeline(Store(":memory:")), speech=engine, clips_dir=tmp_path)
    with TestClient(app) as client:
        for headers in [{}, {"consent": "no"}, {**CONSENT, "language": "xx"}]:
            assert client.post("/api/imports", headers=headers, content=b"x").status_code == 422
        for audio, error in [(b"not audio", "invalidAudio"), (b"RIFF1234WAVE", "invalidAudio"),
                             (recording(), "noVoice")]:
            resp = client.post("/api/imports", headers=CONSENT, content=audio)
            assert resp.status_code == 202
            assert wait_for(client, resp.json()["id"])["error"] == error
        monkeypatch.setattr(imports, "MAX_SAMPLES", 100)
        resp = client.post("/api/imports", headers=CONSENT, content=recording())
        assert wait_for(client, resp.json()["id"])["error"] == "tooLong"
        monkeypatch.setattr(imports, "MAX_BYTES", 10)
        resp = client.post("/api/imports", headers=CONSENT, content=recording())
        assert resp.status_code == 413
        assert client.get("/api/sessions").json() == []


@pytest.mark.parametrize("keep", [False, True])
def test_upload_restart_and_delete(tmp_path: Path, monkeypatch: pytest.MonkeyPatch,
                                   keep: bool) -> None:
    path = tmp_path / "app.db"
    store = Store(path)
    lines = iter(["दो चम्मच घी डाला।", "अब गाजर डाल के भूनो।",
                  "जो घी पहले डाला था वो दो नहीं ढाई चम्मच था।"])
    monkeypatch.setattr(imports, "intervals", lambda pcm: [(0, 4000), (4800, 8000), (9600, 16000)])

    def transcribe(pcm: bytes, language: str) -> tuple[str, str]:
        assert language == "hi"
        return next(lines), "hi"

    engine = SpeechEngine(lambda pcm: pytest.fail("Expected file ASR"), transcribe_file=transcribe)
    with TestClient(create_app(RealPipeline(store), speech=engine, clips_dir=tmp_path)) as client:
        headers = {**CONSENT, "clips": "yes" if keep else "no", "language": "hi"}
        resp = client.post("/api/imports", headers=headers, content=recording())
        job = wait_for(client, resp.json()["id"])
        assert job["stage"] == "done" and job["total"] == job["processed"] == 3
        assert job["duration_ms"] == 1000
        route = "/api/sessions/" + job["session_id"]
        data = client.get(route).json()
        assert data["status"] == "review" and data["mode"] == "import"
        assert [(s["ingredient"], s["qty"]) for s in data["state"]["steps"]] == [
            ("ghee", 2.5), ("gajar", None)]
        assert [u["start_ms"] for u in data["evidence"]] == [0, 300, 600]
        assert all(u["origin"] == "replay" and u["clip"] == keep for u in data["evidence"])
        assert all("asr_ms" in a for a in data["attempts"])
        save = client.post(route + "/save", json={"revision": data["state"]["revision"]})
        assert save.status_code == 200
    store.close()
    reopened = Store(path)
    with TestClient(create_app(RealPipeline(reopened), clips_dir=tmp_path)) as client:
        result = client.get(route).json()
        assert result["state"] == data["state"] and result["status"] == "saved"
        assert result["history"] == data["history"]
        clip = route + "/clips/" + result["evidence"][-1]["id"]
        response = client.get(clip)
        if keep:
            with wave.open(io.BytesIO(response.content)) as audio:
                assert audio.getnframes() == 6400 and audio.getframerate() == 16000
        else:
            assert response.status_code == 404 and not list(tmp_path.rglob("*.wav"))
        assert client.delete(route + "?confirmed=true").status_code == 204
        assert client.get(clip).status_code == 404 and not list(tmp_path.rglob("*.wav"))
    reopened.close()


def test_cancel_during_recognition(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    started, release = threading.Event(), threading.Event()

    def recognize(pcm: bytes) -> tuple[str, str]:
        started.set()
        assert release.wait(5)
        return "Ab doodh daalo.", "hi"

    monkeypatch.setattr(imports, "intervals", lambda pcm: [(0, 8000), (8000, 16000)])
    app = create_app(RealPipeline(Store(":memory:")), speech=SpeechEngine(recognize),
                     clips_dir=tmp_path)
    with TestClient(app) as client:
        job = client.post("/api/imports", headers=CONSENT, content=recording()).json()
        assert started.wait(5)
        url = "/api/imports/" + job["id"]
        try:
            assert client.get("/api/health").json()["import_id"] == job["id"]
            sid = client.get(url).json()["session_id"]
            assert client.delete(f"/api/sessions/{sid}?confirmed=true").status_code == 409
            assert client.post("/api/imports", headers=CONSENT, content=b"x").status_code == 409
            with client.websocket_connect("/ws") as ws:
                ws.send_json({"type": "start", "mode": "typed"})
                assert ws.receive_json()["reason"] == "recording_in_progress"
            assert client.delete(url).json()["stage"] == "stopping"
        finally:
            release.set()
        done = wait_for(client, job["id"])
        assert done["stage"] == "cancelled" and done["processed"] == 1
        data = client.get("/api/sessions/" + sid).json()
        assert data["status"] == "incomplete" and data["gaps"][0]["reason"] == "cancelled"
        assert client.post(f"/api/sessions/{sid}/save", json={"revision": 1}).status_code == 409
        assert not client.get("/api/health").json()["active"]


def test_mixed_measures(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lines = iter(["Add 2 cups of milk, now add one cup of sugar, add a spoon of butter.",
                  "Do not add salt. If you add tomatoes, stir the onions.",
                  "Add 2.5 teaspoons of salt. Add half a cup of water.",
                  "Add 1/3 cup of milk.", "Add two onions and three tomatoes."])
    monkeypatch.setattr(imports, "intervals", lambda p: [(i, i+3200) for i in range(0,16000,3200)])
    app = create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path,
                     speech=SpeechEngine(lambda pcm: (next(lines), "en")))
    with TestClient(app) as client:
        key = client.post("/api/imports", headers=CONSENT, content=recording()).json()["id"]
        result = wait_for(client, key)
        data = client.get("/api/sessions/" + result["session_id"]).json()
        assert data["status"] == "incomplete"
        assert len(data["state"]["pending_utterance_ids"]) == 2
        assert [(s["ingredient"], s["qty"], s["unit"]) for s in data["state"]["steps"]] == [
            ("doodh", 2, "cup"), ("cheeni", 1, "cup"), ("makkhan", 1, "chamach"),
            ("namak", 2.5, "tsp"), ("paani", 0.5, "cup")]
        assert all(s["phase"] == "instruction" for s in data["state"]["steps"])


def test_review_copy_is_independent_and_typed(tmp_path: Path,
                                              monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(imports, "intervals", lambda pcm: [(0, 16000)])
    pipe = RealPipeline(Store(":memory:"))
    engine = SpeechEngine(lambda pcm: ("unclear phrase", "en"))
    with TestClient(create_app(pipe, speech=engine, clips_dir=tmp_path)) as client:
        headers = {**CONSENT, "clips": "yes", "recipe-title": "Roasted%20carrots"}
        job = client.post("/api/imports", headers=headers, content=recording()).json()
        sid = wait_for(client, job["id"])["session_id"]
        route = "/api/sessions/" + sid
        original = client.get(route).json()
        assert original["state"]["dish"] == "Roasted carrots"
        assert original["status"] == "incomplete" and original["evidence"][0]["clip"]
    # Reopening without speech weights still allows a text correction.
    with TestClient(create_app(pipe, clips_dir=tmp_path)) as client:
        assert client.post("/api/imports", headers=CONSENT, content=b"x").status_code == 503
        edit = "/api/imports/" + sid + "/copy"
        assert client.post(edit, json={"title": "", "lines": ["  "]}).status_code == 422
        payload = {"title": "Carrots", "lines": ["Grate one kilo of carrots.", "Add milk."]}
        key = client.post(edit, json=payload).json()["id"]
        new_sid = wait_for(client, key)["session_id"]
        copy = client.get("/api/sessions/" + new_sid).json()
        assert new_sid != sid and copy["mode"] == "edited" and copy["status"] == "review"
        assert copy["state"]["dish"] == "Carrots" and len(copy["state"]["steps"]) == 2
        assert all(e["origin"] == "typed" and not e["clip"] for e in copy["evidence"])
        assert client.get(route).json() == original
        assert client.delete(route + "?confirmed=true").status_code == 204
        assert not list(tmp_path.rglob("*.wav"))
        assert client.get("/api/sessions/" + new_sid).json() == copy


def test_decoder_failures(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(imports, "intervals", lambda pcm: [(0, 8000), (8000, 16000)])
    calls = iter(["add salt " + "salt " * 20])

    def recognize(pcm: bytes) -> tuple[str, str]:
        if text := next(calls, None):
            return text, "en"
        raise RuntimeError("decoder failed")

    app = create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path,
                     speech=SpeechEngine(recognize))
    with TestClient(app) as client:
        key = client.post("/api/imports", headers=CONSENT, content=recording()).json()["id"]
        job = wait_for(client, key)
        data = client.get("/api/sessions/" + job["session_id"]).json()
        assert data["status"] == "incomplete" and data["state"]["steps"] == []
        assert data["gaps"][0]["reason"] == "speech_unrecognized"
        assert data["gaps"][1]["reason"] == "speech_processing_failed"


def test_spoken_preparation_and_ranges(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    lines = iter(["आज मैंने चार प्याज लिए हैं।", "एक प्याज अलग रख लिया।",
                  "एक प्याज रख लिया।", "Add two and a half cups of milk.",
                  "Add 2 to 3 teaspoons of sugar."])
    monkeypatch.setattr(imports, "intervals",
                        lambda pcm: [(i, i+3200) for i in range(0, 16000, 3200)])
    app = create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path,
                     speech=SpeechEngine(lambda pcm: (next(lines), "hi")))
    with TestClient(app) as client:
        key = client.post("/api/imports", headers=CONSENT, content=recording()).json()["id"]
        result = wait_for(client, key)
        data = client.get("/api/sessions/" + result["session_id"]).json()
        assert len(data["state"]["pending_utterance_ids"]) == 1
        assert [(s["action"], s["qty"], s["qty_max"]) for s in data["state"]["steps"]] == [
            ("lena", 4, None), ("reserve", 1, None),
            ("daalna", 2.5, None), ("daalna", 2, 3)]


def test_measured_list_shares_verb_and_preserves_voice(tmp_path: Path,
                                                      monkeypatch: pytest.MonkeyPatch) -> None:
    text = "Add 2 cups of milk, now add 1 cup of sugar, and a spoon of butter."
    monkeypatch.setattr(imports, "intervals", lambda pcm: [(0, 16000)])
    engine = SpeechEngine(lambda pcm: (text, "en"))
    app = create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path, speech=engine)
    with TestClient(app) as client:
        job = client.post("/api/imports", headers=CONSENT | {"clips": "yes"},
                          content=recording()).json()
        sid = wait_for(client, job["id"])["session_id"]
        data = client.get("/api/sessions/" + sid).json()
        assert data["status"] == "review"
        assert data["evidence"][0]["clip"] and data["evidence"][0]["text"] == text
        steps = data["state"]["steps"]
        assert [(s["ingredient"], s["qty"], s["unit"]) for s in steps] == [
            ("doodh", 2, "cup"), ("cheeni", 1, "cup"), ("makkhan", 1, "chamach")]
        assert all(s["phase"] == "instruction" for s in steps)
        assert all(u["text"] in text for u in data["evidence"])


@pytest.mark.parametrize("line", [
    "Do not add one cup of milk and two cups of sugar.",
    "If needed, add one cup of milk and two cups of sugar.",
    "Add one cup of milk and sugar.",
    "Add one cup of milk or two cups of sugar.",
    "Add one cup of milk and two cups of sugar?",
    "Add a cup of milk and half a spoon of sugar unless already sweet.",
])
def test_measured_list_does_not_infer_ambiguous_additions(line: str) -> None:
    from tests.test_delivery import session

    assert not session(line).load("s")[0].steps
