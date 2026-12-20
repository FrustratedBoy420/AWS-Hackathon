"""Synthetic PCM with a deterministic recognizer. No recordings or downloaded weights."""
import json
import wave
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from server.app import create_app
from server.asr import Silero, SpeechEngine, plausible_text
from server.pipeline import RealPipeline
from server.store import Store

SILENCE = bytes(1024)
VOICE = b"\x01\x00" * 512


def test_silero_streaming_silence() -> None:
    detect = Silero()
    assert not any(detect(SILENCE) for _ in range(20))


@pytest.mark.parametrize("consent", [True, False])
def test_live_demo_flushes_on_stop_and_reopens(tmp_path: Path, consent: bool) -> None:
    lines = json.loads(Path("fixtures/halwa.json").read_text("utf-8"))["lines"]
    cook = iter(line["text"] for line in lines if line["source"] == "cook")
    engine = SpeechEngine(lambda pcm: (next(cook), "hi"), lambda: lambda b: b == VOICE)
    pipe = RealPipeline(Store(":memory:"))
    app = create_app(pipe, speech=engine, clips_dir=tmp_path)
    with TestClient(app) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "live", "clips_allowed": consent})
        sid = ws.receive_json()["session_id"]
        seq = 0
        ws.send_bytes(b"bad")
        assert ws.receive_json()["reason"] == "invalid_audio_frame"
        for i in range(6):
            for pcm in [VOICE] * 8 + [SILENCE] * (15 if i < 5 else 0):
                frame = seq.to_bytes(4, "little") + pcm
                ws.send_bytes(frame)
                if seq == 0:
                    ws.send_bytes(frame)
                seq += 1
        ws.send_json({"type": "stop"})
        finals = []
        while True:
            msg = ws.receive_json()
            if msg["type"] == "utterance":
                finals.append(msg["utterance"])
            if msg.get("state") and msg["state"]["stopped"]:
                break
        assert len(finals) == 6
        assert finals[0]["start_ms"] == 0 and finals[0]["end_ms"] == 23 * 32
        assert len({u["segment_key"] for u in finals}) == 6
        body = client.get(f"/api/sessions/{sid}").json()
        assert body["origin"] == "live"
        steps = body["state"]["steps"]
        assert [(s["ingredient"], s["qty"]) for s in steps] == [
            ("ghee", 2.5), ("gajar", None), ("doodh", None)]
        assert "paani wapas" in steps[2]["cue_text"]
        uid = steps[2]["cue_utterance_id"]
        response = client.get(f"/api/clips/{uid}")
        if consent:
            assert response.status_code == 200
            assert response.headers["Cache-Control"] == "no-store"
            assert client.head(f"/api/clips/{uid}").status_code == 200
            assert list(tmp_path.glob("*.wav")) == [tmp_path / f"{uid}.wav"]
            with wave.open(str(tmp_path / f"{uid}.wav")) as wav:
                assert wav.getframerate() == 16000
                assert wav.readframes(wav.getnframes()).endswith(VOICE * 8)
        else:
            assert response.status_code == 404
            assert not list(tmp_path.glob("*.wav"))


def test_gap_never_commits_a_truncated_statement(tmp_path: Path) -> None:
    engine = SpeechEngine(lambda pcm: ("Do chamach ghee daala.", "hi"), lambda: lambda b: True)
    pipe = RealPipeline(Store(":memory:"))
    app = create_app(pipe, speech=engine, clips_dir=tmp_path)
    with TestClient(app) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": "live"})
        sid = ws.receive_json()["session_id"]
        ws.send_bytes(bytes(4) + VOICE)
        ws.send_bytes((2).to_bytes(4, "little") + VOICE)
        assert ws.receive_json()["reason"] == "audio_gap_restart_session"
    assert pipe.load(sid)[1] == []


def test_capture_continues_during_inference(tmp_path: Path) -> None:
    from threading import Event

    started, release = Event(), Event()

    def recognize(pcm: bytes) -> tuple[str, str]:
        started.set()
        assert release.wait(5)
        return "Do chamach ghee daala.", "hi"

    engine = SpeechEngine(recognize, lambda: lambda b: b == VOICE)
    pipe = RealPipeline(Store(":memory:"))
    with TestClient(create_app(pipe, speech=engine, clips_dir=tmp_path)) as client:
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "live"})
            ws.receive_json()
            for i, pcm in enumerate([VOICE] * 8 + [SILENCE] * 15):
                ws.send_bytes(i.to_bytes(4, "little") + pcm)
            assert started.wait(5)
            try:
                ws.send_bytes(b"bad")
                assert ws.receive_json()["reason"] == "invalid_audio_frame"
            finally:
                release.set()
            ws.send_json({"type": "stop"})
            assert ws.receive_json()["type"] == "utterance"
            assert ws.receive_json()["state"]["steps"][0]["qty"] == 2
            assert ws.receive_json()["state"]["stopped"]


def test_frame_overload_fails_without_blocking() -> None:
    import asyncio

    from server.asr import LiveSpeech

    async def run() -> None:
        async def unused(messages: list[object]) -> None:
            pytest.fail("No transcript expected")

        engine = SpeechEngine(lambda pcm: ("", "hi"), lambda: lambda b: False)
        live = LiveSpeech(engine, "test", RealPipeline(Store(":memory:")), unused, None)
        for _ in range(live.frames.maxsize):
            live.feed(SILENCE)
        with pytest.raises(asyncio.QueueFull):
            live.feed(VOICE)
        await live.close(False)

    asyncio.run(run())


def test_wav_replay_never_claims_live_input(tmp_path: Path) -> None:
    engine = SpeechEngine(lambda pcm: ("Do chamach ghee daala.", "hi"), lambda: lambda b: True)
    pipe = RealPipeline(Store(":memory:"))
    with TestClient(create_app(pipe, speech=engine, clips_dir=tmp_path)) as client:
        assert client.get("/api/capabilities").json()["speech"]
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "wav"})
            assert ws.receive_json()["type"] == "state"
            ws.send_bytes(bytes(4) + VOICE)
            ws.send_json({"type": "stop"})
            assert ws.receive_json()["utterance"]["origin"] == "replay"
            assert ws.receive_json()["state"]["steps"][0]["qty"] == 2
            assert ws.receive_json()["state"]["stopped"]


def test_wav_requires_speech_engine() -> None:
    with TestClient(create_app(RealPipeline(Store(":memory:")))) as client:
        assert not client.get("/api/capabilities").json()["speech"]
        with client.websocket_connect("/ws") as ws:
            ws.send_json({"type": "start", "mode": "wav"})
            assert ws.receive_json()["reason"] == "speech_unavailable"


def test_unattached_files_are_not_playable_in_production(tmp_path: Path) -> None:
    (tmp_path / "unrelated.wav").write_bytes(b"RIFF")
    with TestClient(create_app(RealPipeline(Store(":memory:")), clips_dir=tmp_path)) as client:
        assert client.get("/api/clips/unrelated").status_code == 404


@pytest.mark.parametrize("mode", ["live", "wav"])
@pytest.mark.parametrize(
    "damaged", ["कड़ाही, " * 4, "add milk " * 4, "भूनो " + "ँ" * 8, "दो चम्मच घी \ufffd"]
)
def test_damaged_turn_is_skipped_and_next_turn_survives(
    tmp_path: Path, mode: str, damaged: str
) -> None:
    clean = "Do chamach ghee daala."
    turns = iter([damaged, clean])
    engine = SpeechEngine(lambda _: (next(turns), "hi"), lambda: lambda b: b == VOICE)
    store = Store(":memory:")
    app = create_app(RealPipeline(store), speech=engine, clips_dir=tmp_path)
    with TestClient(app) as client, client.websocket_connect("/ws") as ws:
        ws.send_json({"type": "start", "mode": mode})
        sid = ws.receive_json()["session_id"]
        for i, pcm in enumerate([VOICE] * 8 + [SILENCE] * 15 + [VOICE] * 8):
            ws.send_bytes(i.to_bytes(4, "little") + pcm)
        ws.send_json({"type": "stop"})
        assert ws.receive_json().get("reason") == "speech_unrecognized"
        assert ws.receive_json()["utterance"]["text"] == clean
        assert ws.receive_json()["state"]["steps"][0]["qty"] == 2
        assert ws.receive_json()["state"]["stopped"]
    assert [u.text for u in store.evidence(sid)] == [clean]
    assert len(store.attempts(sid)) == 1


@pytest.mark.parametrize(
    "text",
    [
        "नहीं, नहीं, दो नहीं, ढाई चम्मच था।",
        "थोड़ा-थोड़ा करके दूध डालो।",
        "No, no, I said two and a half.",
        "दही नहीं, ढाई चम्मच घी।",
    ],
)
def test_correction_repetition_is_allowed(text: str) -> None:
    assert plausible_text(text)
