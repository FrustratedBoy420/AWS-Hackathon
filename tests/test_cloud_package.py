"""A cloud build must identify server storage even when the browser sees localhost."""
import io
import zipfile
from pathlib import Path

import pytest

from scripts.package_release import cloud_archive


def sample(html: bytes, js: bytes) -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.comment = b"commit"
        archive.writestr("Miraaz/web/index.html", html)
        archive.writestr("Miraaz/web/app.js", js)
        archive.writestr("Miraaz/web/unrelated", b"unchanged")
    return buf.getvalue()


def test_cloud_flag_only_changes_the_page() -> None:
    web = Path(__file__).resolve().parents[1] / "web"
    raw = sample((web / "index.html").read_bytes(), (web / "app.js").read_bytes())
    with (zipfile.ZipFile(io.BytesIO(raw)) as local,
          zipfile.ZipFile(io.BytesIO(cloud_archive(raw))) as cloud):
        assert cloud.testzip() is None
        assert cloud.comment == local.comment
        assert cloud.namelist() == local.namelist()
        for name in local.namelist():
            if name == "Miraaz/web/index.html":
                assert b"data-cloud-storage" not in local.read(name)
                assert b'data-cloud-storage="true"' in cloud.read(name)
            else:
                assert cloud.read(name) == local.read(name)


def test_unsupported_pages_fail_closed() -> None:
    with pytest.raises(ValueError, match="notices"):
        cloud_archive(sample(b'<html lang="en">', b""))
    with pytest.raises(ValueError, match="mark"):
        cloud_archive(sample(b"<html>", b"dataset.cloudStorage"))
