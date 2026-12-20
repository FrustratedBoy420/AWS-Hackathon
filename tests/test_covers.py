"""Only saved recipes own covers. Originals and their metadata never enter the database."""
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from PIL import Image

from server.app import create_app
from server.covers import MAX_BYTES
from server.pipeline import RealPipeline
from server.store import Store


def example(format_name: str = "JPEG") -> bytes:
    stream = BytesIO()
    photo = Image.new("RGB", (2080, 1040), "teal")
    meta = Image.Exif()
    meta[270] = "private caption"
    meta[274] = 6
    photo.save(stream, format_name, exif=meta.tobytes())
    return stream.getvalue()


def setup_recipe(store: Store, sid: str) -> None:
    store.create_session(sid, False)
    store.begin_capture(sid, "typed")
    store.stop_session(sid)
    store.save_recipe(sid, 0, False)


@pytest.mark.parametrize("fmt", ["JPEG", "PNG", "WEBP"])
def test_cover_persistence_and_cleanup(tmp_path: Path, fmt: str) -> None:
    database = tmp_path / "covers.db"
    store = Store(database)
    setup_recipe(store, "a")
    setup_recipe(store, "b")
    path = "/api/sessions/a/cover"
    headers = {"content-type": f"image/{fmt.lower()}"}
    with TestClient(create_app(RealPipeline(store), clips_dir=tmp_path)) as c:
        assert c.put(path, content=example(fmt), headers=headers).status_code == 204
        assert c.get("/api/sessions/a").json()["has_cover"]
        assert c.get("/api/sessions/b/cover").status_code == 404
        assert c.get("/api/sessions/b").json()["has_cover"] is False
    store.close()
    reopened = Store(database)
    with TestClient(create_app(RealPipeline(reopened), clips_dir=tmp_path)) as c:
        for suffix, expected in [("", (960, 1920)), ("?thumbnail=true", (160, 320))]:
            response = c.get(path + suffix)
            assert response.headers["cache-control"] == "no-store"
            assert response.headers["content-type"] == "image/jpeg"
            assert b"private caption" not in response.content
            with Image.open(BytesIO(response.content)) as image:
                assert image.size == expected and not image.getexif()
        assert c.delete(path).status_code == 204
        assert c.get(path).status_code == 404
        assert c.get("/api/sessions/a").json()["status"] == "saved"
        assert c.put(path, content=example(fmt), headers=headers).status_code == 204
        assert c.delete("/api/sessions/a?confirmed=true").status_code == 204
        assert reopened.cover("a", False) is None and reopened.cover("a", True) is None
    reopened.close()


def test_bad_image_keeps_existing_photo(tmp_path: Path) -> None:
    store = Store(":memory:")
    setup_recipe(store, "a")
    path = "/api/sessions/a/cover"
    headers = {"content-type": "image/jpeg"}
    with TestClient(create_app(RealPipeline(store), clips_dir=tmp_path)) as c:
        store.create_session("draft", False)
        photo = example()
        for sid in ("draft", "absent"):
            r = c.put(f"/api/sessions/{sid}/cover", content=photo, headers=headers)
            assert r.status_code == 409
        assert c.put(path, content=photo, headers=headers).status_code == 204
        original = c.get(path).content
        assert c.put(path, content=photo).status_code == 415
        assert c.put(path, content=b"bad file", headers=headers).status_code == 422
        assert c.put(path, content=bytes(MAX_BYTES+1), headers=headers).status_code == 413
        assert c.get(path).content == original
