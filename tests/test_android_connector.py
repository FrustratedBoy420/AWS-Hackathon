"""Exercise the USB connection lifecycle without touching anyone's phone."""
import subprocess
import sys

import pytest

from scripts import connect_android


def test_wait_for_backend(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setattr(sys, "argv", ["connect_android"])
    monkeypatch.setattr(connect_android.shutil, "which", lambda _: "/example/adb")
    monkeypatch.setattr(connect_android, "ready", lambda: False)
    monkeypatch.setattr(subprocess, "run", lambda *a, **kw: pytest.fail("ran adb too early"))
    with pytest.raises(SystemExit) as exc:
        connect_android.main()
    assert exc.value.code == 2


@pytest.mark.parametrize("busy", [True, False])
def test_connector_only_removes_its_own_mapping(monkeypatch: pytest.MonkeyPatch,
                                                busy: bool) -> None:
    monkeypatch.setattr(sys, "argv", ["connect_android", "--serial", "phone"])
    monkeypatch.setattr(connect_android.shutil, "which", lambda _: "/example/adb")
    monkeypatch.setattr(connect_android, "ready", lambda: True)
    calls = []

    def run(command: list[str], *, check: bool, timeout: int) -> None:
        assert command[:3] == ["/example/adb", "-s", "phone"]
        assert check and timeout > 0
        calls.append(command[3:])
        if busy and "--no-rebind" in command:
            raise subprocess.CalledProcessError(1, "busy")

    monkeypatch.setattr(subprocess, "run", run)
    monkeypatch.setattr("builtins.input", lambda _: "")
    assert connect_android.main() == int(busy)
    expected = [["get-state"], ["reverse", "--no-rebind", "tcp:8765", "tcp:8765"]]
    if not busy:
        expected.append(["reverse", "--remove", "tcp:8765"])
    assert calls == expected
