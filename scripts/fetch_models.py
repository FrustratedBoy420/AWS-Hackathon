"""Download the pinned local runtime and models, and check every SHA-256 digest.

Only official sources (DECISIONS.md D-015, D-019):
- llama.cpp b13368 (= release v1.2.0), Windows or Linux CPU x64 build, from github.com/ggml-org/llama.cpp
- Qwen3.5-4B Q4_K_M GGUF (Apache-2.0), the exact file the baseline measured, from huggingface.co/unsloth
- faster-whisper small (MIT), from huggingface.co/Systran, pinned revision

About 3.25 GB in total. Everything lands in tools/ and models/, which git ignores.
A file that already exists is verified, never replaced. A digest mismatch stops the script.

Run from the repo root:
    .venv\\Scripts\\python.exe scripts\\fetch_models.py            # everything
    .venv\\Scripts\\python.exe scripts\\fetch_models.py whisper    # one item: llama | qwen | whisper
"""

from __future__ import annotations

import hashlib
import platform
import sys
import tarfile
import urllib.request
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WHISPER_REV = "536b0662742c02347bc0e980a01041f333bce120"
HF_WHISPER = f"https://huggingface.co/Systran/faster-whisper-small/resolve/{WHISPER_REV}/"

# (url, destination, bytes, sha256). sha256 None = small text file pinned by the revision in its URL.
ITEMS: dict[str, list[tuple[str, Path, int, str | None]]] = {
    "llama": [(
        "https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-win-cpu-x64.zip",
        ROOT / "tools" / "downloads" / "llama-b13368-bin-win-cpu-x64.zip",
        27446602,
        "6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f",
    )],
    "qwen": [(
        "https://huggingface.co/unsloth/Qwen3.5-4B-GGUF/resolve/main/Qwen3.5-4B-Q4_K_M.gguf",
        ROOT / "models" / "qwen3.5-4b" / "Qwen3.5-4B-Q4_K_M.gguf",
        2740937888,
        "00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4",
    )],
    "whisper": [
        (HF_WHISPER + "model.bin", ROOT / "models" / "faster-whisper-small" / "model.bin", 483546902,
         "3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671"),
        (HF_WHISPER + "config.json", ROOT / "models" / "faster-whisper-small" / "config.json", 2370, None),
        (HF_WHISPER + "tokenizer.json", ROOT / "models" / "faster-whisper-small" / "tokenizer.json", 2203239, None),
        (HF_WHISPER + "vocabulary.txt", ROOT / "models" / "faster-whisper-small" / "vocabulary.txt", 459861, None),
    ],
}
LLAMA_DIR = ROOT / "tools" / "llama.cpp-b13368"
LINUX = sys.platform == "linux"
LLAMA_SERVER = LLAMA_DIR / ("llama-b13368/llama-server" if LINUX else "llama-server.exe")
if LINUX:
    ITEMS["llama"] = [(
        "https://github.com/ggml-org/llama.cpp/releases/download/b13368/llama-b13368-bin-ubuntu-x64.tar.gz",
        ROOT / "tools/downloads/llama-b13368-bin-ubuntu-x64.tar.gz",
        24501903,
        "20bc773e5520fd593df1cd7f51d9845f4b7e565296fbda940db739727358ba83",
    )]


def ok(path: Path, size: int, sha: str | None) -> bool:
    if path.stat().st_size != size:
        return False
    if sha is None:
        return True
    with path.open("rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest() == sha


def fetch(url: str, dest: Path, size: int, sha: str | None) -> None:
    if dest.exists():
        if not ok(dest, size, sha):
            raise SystemExit(f"{dest} exists but does not match the pinned size or digest. No change made.")
        print(f"verified  {dest.relative_to(ROOT)}")
        return
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_name(dest.name + ".part")
    print(f"download  {url}  ({size / 1e6:.1f} MB)", flush=True)
    with urllib.request.urlopen(url, timeout=120) as r, part.open("wb") as f:  # noqa: S310 - pinned https URLs
        while block := r.read(1 << 20):
            f.write(block)
    if not ok(part, size, sha):
        part.unlink()
        raise SystemExit(f"Size or digest mismatch for {url}. Deleted the partial file.")
    part.rename(dest)
    print(f"verified  {dest.relative_to(ROOT)}")


def main(names: list[str]) -> None:
    for name in names or list(ITEMS):
        if name == "llama" and (sys.platform not in {"linux", "win32"} or
                                platform.machine().lower() not in {"amd64", "x86_64"}):
            raise SystemExit("Automatic llama-server installation supports Linux and Windows x64.")
        for item in ITEMS[name]:
            fetch(*item)
        if name == "llama" and not LLAMA_SERVER.is_file():
            archive = ITEMS["llama"][0][1]
            if LINUX:
                with tarfile.open(archive, "r:gz") as tar:
                    tar.extractall(LLAMA_DIR, filter="data")
            else:
                with zipfile.ZipFile(archive) as z:
                    z.extractall(LLAMA_DIR)  # noqa: S202 - verified, pinned Windows ZIP
            print(f"extracted {LLAMA_DIR.relative_to(ROOT)}")


if __name__ == "__main__":
    main(sys.argv[1:])
