"""Exercise a permissioned file against the app in an isolated, disposable directory."""
from __future__ import annotations

import argparse
import json
import os
import tempfile
import time
from pathlib import Path
from typing import Any

from fastapi.testclient import TestClient

from server.app import create_app
from server.asr import SpeechEngine
from server.imports import MAX_BYTES
from server.pipeline import RealPipeline
from server.store import Store


def check(file: Path, speech: SpeechEngine, directory: Path, language: str, clips: bool,
          agent_port: int | None) -> dict[str, Any]:
    agent = None
    if agent_port:
        from server.agent import LocalAgent

        agent = LocalAgent(port=agent_port)
    db = directory / "check.db"
    root = directory / "clips"
    store = Store(db)
    start = time.monotonic()
    try:
        app = create_app(RealPipeline(store, agent), clips_dir=root, speech=speech, protected=True)
        with TestClient(app, base_url="http://127.0.0.1") as client:
            client.get("/").raise_for_status()
            headers = {"consent": "yes", "language": language, "clips": "yes" if clips else "no"}
            with file.open("rb") as audio:
                response = client.post("/api/imports", headers=headers, content=audio)
            key = response.raise_for_status().json()["id"]
            while True:
                job = client.get(f"/api/imports/{key}").raise_for_status().json()
                if job["stage"] == "done":
                    break
                if job["stage"] in {"cancelled", "failed"}:
                    raise SystemExit(job["error"] or job["stage"])
                time.sleep(0.25)
            elapsed = round(time.monotonic() - start, 2)
            route = "/api/sessions/" + job["session_id"]
            data = client.get(route).raise_for_status().json()
            incomplete = data["status"] == "incomplete"
            save = {"revision": data["state"]["revision"], "incomplete": incomplete}
            client.post(route + "/save", json=save).raise_for_status()
    finally:
        store.close()

    store = Store(db)
    try:
        app = create_app(RealPipeline(store), clips_dir=root, protected=True)
        with TestClient(app, base_url="http://127.0.0.1") as client:
            client.get("/").raise_for_status()
            after = client.get(route).raise_for_status().json()
            if not after["saved_at"] or any(
                data[k] != after[k] for k in ("state", "history", "evidence", "gaps")
            ):
                raise SystemExit("Saved projection or evidence changed on restart")
            utterances = [u for u in after["evidence"] if "." not in u["id"]]
            for u in utterances:
                if u["clip"] != clips:
                    raise SystemExit("Unexpected clip retention")
                if clips:
                    audio_url = route + "/clips/" + u["id"]
                    wav = client.get(audio_url).raise_for_status().content
                    if not wav.startswith(b"RIFF"):
                        raise SystemExit("Could not reopen voice clip")
            for language_code in ("en", "hi", "ur"):
                pdf = client.get(route + "/recipe.pdf?lang=" + language_code).raise_for_status()
                if not pdf.content.startswith(b"%PDF-"):
                    raise SystemExit("Recipe export failed")
            client.delete(route + "?confirmed=true").raise_for_status()
            if client.get(route + "/recipe.pdf").status_code != 404:
                raise SystemExit("Deleted recipe still available for export")
            if client.get(route).status_code != 404 or any(root.rglob("*.wav")):
                raise SystemExit("Deletion check failed")
    finally:
        store.close()
    return {
        "model": speech.label, "duration_ms": job["duration_ms"], "processing_seconds": elapsed,
        "segments": job["total"], "transcripts": len(utterances), "clip_consent": clips,
        "steps": len(data["state"]["steps"]), "gaps": len(data["gaps"]),
        "pending": len(data["state"]["pending_utterance_ids"]),
        "agent_writes": sum(r["decided_by"] == "agent" for r in data["history"]),
        "saved_status": after["status"], "restart": True, "pdfs": 3, "deletion": True,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("recording", type=Path)
    parser.add_argument("--language", choices=["hi", "en", "auto"], default="hi")
    parser.add_argument("--clips", action="store_true", help="Temporarily retain and replay clips")
    parser.add_argument("--agent-port", type=int)
    parser.add_argument("--model", type=Path,
                        default=os.getenv("MIRAAZ_WHISPER_DIR", "models/faster-whisper-small"))
    args = parser.parse_args()
    if not args.recording.is_file() or args.recording.stat().st_size > MAX_BYTES:
        parser.error("Choose an audio file up to 64 MiB")
    speech = SpeechEngine.local(args.model)
    with tempfile.TemporaryDirectory() as tmp:
        result = check(args.recording, speech, Path(tmp), args.language, args.clips, args.agent_port)
    print(json.dumps(result, indent=2))
    if result["saved_status"] == "incomplete" or (args.agent_port and not result["agent_writes"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
