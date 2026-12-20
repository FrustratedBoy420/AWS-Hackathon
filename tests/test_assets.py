"""The offline diagnostic must not run setup, models or services."""
from __future__ import annotations

import hashlib
import os
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from deploy import install
from scripts import fetch_models


def test_fresh_release_check_does_not_write_or_install(tmp_path: Path) -> None:
    for rel in ("deploy/install.py", "scripts/fetch_models.py", "requirements.txt"):
        dest = tmp_path / rel
        dest.parent.mkdir(exist_ok=True)
        shutil.copy(install.ROOT / rel, dest)
    before = set(tmp_path.rglob("*"))
    result = subprocess.run(  # noqa: S603
        [sys.executable, "-S", "deploy/install.py", "--check-assets"], cwd=tmp_path,
        capture_output=True, text=True, timeout=10, check=False, env={**os.environ, "PATH": ""},
    )
    assert result.returncode == 1
    assert "MISSING  Project Python" in result.stdout
    assert "MISSING  Qwen" in result.stdout and "MISSING  Whisper" in result.stdout
    assert "MISSING  llama-server" in result.stdout
    assert not result.stderr and str(tmp_path) not in result.stdout
    assert set(tmp_path.rglob("*")) == before


@pytest.fixture
def prepared(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    env = tmp_path / ".venv"
    python = env / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    python.parent.mkdir(parents=True)
    python.write_bytes(b"unused")
    python.chmod(0o700)
    site = env / ("Lib" if os.name == "nt" else "lib/python3.13") / "site-packages"
    package = site / "test_app-1.0.dist-info"
    package.mkdir(parents=True)
    (package / "METADATA").write_text("Name: test-app\nVersion: 1.0\n")
    (tmp_path / "requirements.txt").write_text("test-app[extra]==1.0  # exact pin\n")
    monkeypatch.setattr(install, "ROOT", tmp_path)
    monkeypatch.setattr(fetch_models, "LLAMA_SERVER", python)
    for group in ("qwen", "whisper"):
        path = tmp_path / group
        path.write_bytes(b"expected")
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        monkeypatch.setitem(fetch_models.ITEMS, group, [("", path, 8, digest)])
    return tmp_path


def test_probe_checks_all_pins_and_mode(prepared: Path, monkeypatch: pytest.MonkeyPatch,
                                       capsys: pytest.CaptureFixture[str]) -> None:
    monkeypatch.setattr(sys, "argv", ["install.py", "--check-assets"])
    with pytest.raises(SystemExit) as ok:
        install.main()
    assert ok.value.code == 0
    assert "SHA-256" in capsys.readouterr().out
    (prepared / "qwen").write_bytes(b"tampered")
    (prepared / "whisper").unlink()
    with pytest.raises(SystemExit) as error:
        install.main()
    assert error.value.code == 1
    output = capsys.readouterr().out
    assert "INVALID  Qwen" in output and "MISSING  Whisper" in output
    assert str(prepared) not in output and "tampered" not in output
    monkeypatch.setattr(sys, "argv", ["install.py", "--mode", "text", "--check-assets"])
    with pytest.raises(SystemExit) as text:
        install.main()
    assert text.value.code == 0
    (prepared / "requirements.txt").write_text("test-app==2.0\n")
    with pytest.raises(SystemExit) as outdated:
        install.main()
    assert outdated.value.code == 1
    assert "INVALID  Direct packages" in capsys.readouterr().out


def test_custom_assets_are_never_labelled_verified(
    prepared: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]
) -> None:
    custom = prepared / "private-model-folder"
    custom.mkdir()
    for name in ("model.bin", "config.json", "tokenizer.json", "vocabulary.json"):
        (custom / name).write_bytes(b"unused")
    monkeypatch.setattr(sys, "argv", ["install.py", "--check-assets", "--mode", "voice",
                                      "--whisper-dir", str(custom)])
    with pytest.raises(SystemExit) as ok:
        install.main()
    assert ok.value.code == 0
    output = capsys.readouterr().out
    assert "unverified" in output and "private-model-folder" not in output
    assert "Qwen" not in output
    (custom / "tokenizer.json").write_bytes(b"")
    with pytest.raises(SystemExit) as invalid:
        install.main()
    assert invalid.value.code == 1


def test_preflight_cannot_be_combined_with_install(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["install.py", "--check-assets", "--check"])
    with pytest.raises(SystemExit) as usage:
        install.main()
    assert usage.value.code == 2
