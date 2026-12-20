"""Start the single-household release, or verify it without opening the app."""
from __future__ import annotations

import argparse
import asyncio
import json
import os
import shutil
import subprocess
import time
from collections.abc import Iterator
from contextlib import closing, contextmanager
from pathlib import Path

import uvicorn

from scripts.fetch_models import ITEMS, LLAMA_SERVER, ok
from server.agent import LocalAgent
from server.app import create_app
from server.asr import SpeechEngine
from server.pipeline import RealPipeline
from server.preflight import ROOT, check_recipe
from server.runtime import household
from server.store import Store
from server.warmup import warmup


def verify(group: str) -> None:
    for _, path, size, digest in ITEMS[group]:
        if not path.is_file() or not ok(path, size, digest):
            raise RuntimeError(f"Missing or unverified {group} assets. "
                               f"Run python scripts/fetch_models.py {group}.")


@contextmanager
def model_server(port: int, executable: Path | None) -> Iterator[LocalAgent]:
    verify("qwen")
    if executable is None:
        if LLAMA_SERVER.is_file():
            executable = LLAMA_SERVER
        elif command := shutil.which("llama-server"):
            executable = Path(command)
    if not executable or not executable.is_file():
        raise RuntimeError("Install llama-server or use --llama-server PATH.")
    agent = LocalAgent(port=port)
    if asyncio.run(agent.ready()):
        raise RuntimeError("The selected model port is already in use.")
    args = [str(executable.resolve()), "-m", str(ITEMS["qwen"][0][1]),
            "--host", "127.0.0.1", "--port", str(port), "-c", "4096", "-np", "1",
            "--reasoning", "off", "--no-webui"]
    # Keep prompts and model completions out of service logs.
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)  # noqa: S603
    try:
        deadline = time.monotonic() + 300
        while True:
            if proc.poll() is not None:
                raise RuntimeError("llama-server stopped during startup. Check port and build.")
            if asyncio.run(agent.ready()) and proc.poll() is None:
                break
            if time.monotonic() >= deadline:
                raise RuntimeError("Model startup timed out.")
            time.sleep(0.5)
        yield agent
    finally:
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait()


def serve(options: argparse.Namespace, agent: LocalAgent | None) -> None:
    speech = None
    if options.mode != "text":
        if options.whisper_dir is None:
            verify("whisper")
        speech = SpeechEngine.local(options.whisper_dir or ITEMS["whisper"][0][1].parent)
    timings = warmup(speech, agent)
    probe = asyncio.run(check_recipe(options.data, agent))
    print(json.dumps({"mode": options.mode, "warmup_ms": timings, "sample": probe,
                      "speech": "custom" if options.whisper_dir else
                                "pinned" if speech else "off"}), flush=True)
    if options.check:
        return
    with closing(Store(options.data / "miraaz.db")) as store:
        app = create_app(RealPipeline(store, agent), speech=speech, protected=True,
                         fixtures_dir=ROOT / "fixtures", clips_dir=options.data / "clips/cues")
        uvicorn.run(app, host="127.0.0.1", port=options.port, access_log=False,
                    proxy_headers=False, ws_max_size=65536)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("full", "voice", "text"), default="full")
    parser.add_argument("--data", type=Path, default=ROOT / "data")
    parser.add_argument("--port", type=int, default=8765)
    parser.add_argument("--model-port", type=int, default=8787)
    parser.add_argument("--llama-server", type=Path)
    parser.add_argument("--whisper-dir", type=Path, help="Explicit custom local Whisper weights")
    parser.add_argument("--check", action="store_true", help="Run checks then exit")
    args = parser.parse_args()
    if not all(1 <= port <= 65535 for port in (args.port, args.model_port)):
        parser.error("Ports must be between 1 and 65535.")
    if args.mode == "full" and args.port == args.model_port:
        parser.error("Choose separate server and model ports.")
    if args.mode != "full" and args.llama_server:
        parser.error("--llama-server requires full mode.")
    if args.mode == "text" and args.whisper_dir:
        parser.error("--whisper-dir requires voice or full mode.")
    if os.name == "posix":
        os.umask(0o077)
    try:
        with household(args.data):
            if args.mode == "full":
                with model_server(args.model_port, args.llama_server) as agent:
                    serve(args, agent)
            else:
                serve(args, None)
    except (RuntimeError, OSError, ValueError) as exc:
        parser.exit(1, f"Miraaz could not start. {exc}\n")


if __name__ == "__main__":
    main()
