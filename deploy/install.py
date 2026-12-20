"""Install dependencies in a project venv, prepare requested models, check and run."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import venv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> None:
    result = subprocess.run(args, cwd=ROOT, check=False)  # noqa: S603
    if result.returncode:
        raise SystemExit(result.returncode)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode", default="full", choices=("text", "voice", "full"))
    p.add_argument("--whisper-dir", type=Path)
    p.add_argument("--llama-server", type=Path)
    p.add_argument("--data", type=Path)
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--model-port", type=int, default=8787)
    p.add_argument("--check", action="store_true")
    args = p.parse_args()
    if sys.version_info[:2] != (3, 13):
        p.error("Use Python 3.13.")
    if args.whisper_dir and args.mode == "text" or args.llama_server and args.mode != "full":
        p.error("Custom paths must match the selected mode.")
    env = ROOT / ".venv"
    python = str(env / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    requirements = ["-r", "requirements.txt", "-c", "deploy/constraints.txt"]
    if uv := shutil.which("uv"):
        if not Path(python).exists():
            run(uv, "venv", "--python", sys.executable, str(env))
        run(uv, "pip", "install", "--python", python, *requirements)
        run(uv, "pip", "check", "--python", python)
    else:
        if not Path(python).exists():
            venv.create(env, with_pip=True)
        run(python, "-m", "pip", "install", *requirements)
        run(python, "-m", "pip", "check")
    models = []
    if args.mode == "full":
        if not args.llama_server:
            models.append("llama")
        models.append("qwen")
    if args.mode != "text" and not args.whisper_dir:
        models.append("whisper")
    if models:
        run(python, "scripts/fetch_models.py", *models)
    flags = ["--mode", args.mode, "--port", str(args.port), "--model-port", str(args.model_port)]
    for key in ("whisper_dir", "llama_server", "data"):
        if path := getattr(args, key):
            flags.extend(["--" + key.replace("_", "-"), str(path.resolve())])
    if args.check:
        flags.append("--check")
    os.chdir(ROOT)
    os.execv(python, [python, "-m", "scripts.launch", *flags])  # noqa: S606


if __name__ == "__main__":
    main()
