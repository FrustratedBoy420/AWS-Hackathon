"""Install dependencies in a project venv, prepare requested models, check and run."""
from __future__ import annotations

import argparse
import os
import shutil
import subprocess
import sys
import venv
from importlib.metadata import distributions
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def run(*args: str) -> None:
    result = subprocess.run(args, cwd=ROOT, check=False)  # noqa: S603
    if result.returncode:
        raise SystemExit(result.returncode)


def package_status(env: Path) -> str:
    """Inspect the project venv's direct pins without importing any installed packages."""
    site = env / ("Lib" if os.name == "nt" else "lib/python3.13") / "site-packages"
    if not site.is_dir():
        return "MISSING"
    try:
        installed = {dist.name.lower().replace("_", "-"): dist.version
                     for dist in distributions(path=[str(site)])}
        lines = (ROOT / "requirements.txt").read_text(encoding="utf-8").splitlines()
        pins = [line.partition("#")[0].strip() for line in lines]
        for pin in filter(None, pins):
            name, _, version = pin.partition("==")
            name = name.partition("[")[0].lower().replace("_", "-")
            if name not in installed:
                return "MISSING"
            if not version or installed[name] != version:
                return "INVALID"
        return "OK" if any(pins) else "INVALID"
    except (OSError, ValueError, AttributeError, KeyError):
        return "INVALID"


def check_assets(args: argparse.Namespace, env: Path, python: Path) -> int:
    """Read only existing local files. Never print user-supplied paths."""
    from scripts import fetch_models as models

    print(f"Miraaz offline check ({args.mode})")
    failures = 0

    def report(status: str, label: str) -> None:
        nonlocal failures
        print(f"{status}  {label}")
        failures += int(status != "OK")

    def inspect(path: Path, label: str, size: int | None = None, digest: str | None = None,
                *, executable: bool = False) -> None:
        try:
            if not path.exists():
                report("MISSING", label)
                return
            valid = path.is_file() and path.stat().st_size > 0 and os.access(path, os.R_OK)
            if executable:
                valid = valid and os.access(path, os.X_OK)
                label += " (executable only)"
            if size is not None:
                valid = valid and models.ok(path, size, digest)
                label += " (SHA-256)" if digest else " (size only)"
        except OSError:
            valid = False
        report("OK" if valid else "INVALID", label)

    def pinned(group: str, label: str) -> None:
        for _, path, size, digest in models.ITEMS[group]:
            inspect(path, f"{label} {path.name}", size, digest)

    inspect(python, "Project Python", executable=True)
    report(package_status(env), "Direct packages")
    if args.mode == "full":
        runtime = args.llama_server or models.LLAMA_SERVER
        if not args.llama_server and not runtime.is_file():
            runtime = Path(shutil.which("llama-server") or runtime)
        inspect(runtime, "llama-server", executable=True)
        pinned("qwen", "Qwen")
    if args.whisper_dir:
        for name in ("model.bin", "config.json", "tokenizer.json", "vocabulary.txt"):
            path = args.whisper_dir / name
            if name == "vocabulary.txt" and not path.exists():
                path = path.with_suffix(".json")
            inspect(path, f"Custom Whisper {path.name} (unverified)")
    elif args.mode != "text":
        pinned("whisper", "Whisper")
    if failures:
        print("Restore missing or invalid files before running the offline launcher.")
    else:
        print("Local prerequisites found. No inference or service startup was attempted.")
    return int(bool(failures))


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--mode", default="full", choices=("text", "voice", "full"))
    p.add_argument("--whisper-dir", type=Path)
    p.add_argument("--llama-server", type=Path)
    p.add_argument("--data", type=Path)
    p.add_argument("--port", type=int, default=8765)
    p.add_argument("--model-port", type=int, default=8787)
    checks = p.add_mutually_exclusive_group()
    checks.add_argument("--check", action="store_true",
                        help="Install, prepare assets and run the startup trial, then exit.")
    checks.add_argument("--check-assets", action="store_true",
                        help="Read local prerequisites only. No installs, downloads or services.")
    args = p.parse_args()
    if sys.version_info[:2] != (3, 13):
        p.error("Use Python 3.13.")
    if args.whisper_dir and args.mode == "text" or args.llama_server and args.mode != "full":
        p.error("Custom paths must match the selected mode.")
    env = ROOT / ".venv"
    python = str(env / ("Scripts/python.exe" if os.name == "nt" else "bin/python"))
    if args.check_assets:
        raise SystemExit(check_assets(args, env, Path(python)))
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
    if "--check-assets" in sys.argv:
        # Import the packaged verifier without creating __pycache__ in a clean extraction.
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(ROOT))
    main()
