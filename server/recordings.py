"""Local evidence retention. Only server-generated names in the dedicated clip directory."""
from __future__ import annotations

import os
import re
import tempfile
import wave
from pathlib import Path

from server.store import Store

_ID = re.compile(r"[a-f0-9]{12,32}-u[0-9]+")
_TEMP = re.compile(r"\.miraaz-[a-zA-Z0-9_-]+\.part")


def write_clip(path: Path, pcm: bytes) -> None:
    path.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
    f = tempfile.NamedTemporaryFile(dir=path.parent, delete=False,
                                    prefix=".miraaz-", suffix=".part")
    temp = Path(f.name)
    try:
        with f:
            with wave.open(f, "wb") as wav:
                wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
                wav.writeframes(pcm)
            f.flush()
            os.fsync(f.fileno())
        temp.replace(path)
    finally:
        temp.unlink(missing_ok=True)


def locate(root: Path, uid: str, reference: str | None) -> Path | None:
    name = f"{uid}.wav"
    if not _ID.fullmatch(uid) or reference not in (name, f"speech/{name}"):
        return None
    path = root / reference
    if path.parent.is_symlink() or path.is_symlink() or not path.is_file():
        return None
    return path


def reconcile(store: Store, root: Path) -> None:
    """Only remove files in the app namespace. Adopt legacy consented cue recordings."""
    for folder in (root, root / "speech"):
        if not folder.is_dir() or folder.is_symlink():
            continue
        for path in folder.iterdir():
            if path.is_symlink() or not path.is_file():
                continue
            if _TEMP.fullmatch(path.name):
                path.unlink()
            if path.suffix != ".wav" or not _ID.fullmatch(path.stem):
                continue
            utt = store.get_utterance(path.stem)
            if utt:
                state = store.load_state(utt.session_id)
                if state.clips_allowed:
                    if folder == root and any(s.cue_utterance_id == utt.id for s in state.steps):
                        store.set_clip(utt.id, path.name)
                        continue
                    if utt.clip_path == path.relative_to(root).as_posix():
                        continue
            path.unlink()
