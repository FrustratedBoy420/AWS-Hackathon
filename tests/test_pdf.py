"""Saved recipe downloads use the reviewed projection, never the transcript."""
from io import BytesIO
from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from pypdf import PdfReader

from server.app import create_app
from server.pdf import WEB, Language, render
from server.pipeline import RealPipeline
from server.store import Store
from tests.test_delivery import run, session
from tests.test_pipeline import run_demo

ROUTE = "/api/sessions/s"
PDF = ROUTE + "/recipe.pdf"


def test_saved_export_lifecycle_and_privacy(tmp_path: Path) -> None:
    pipe = RealPipeline(Store(":memory:"))
    state = run(run_demo(pipe, "s"))
    pipe.store.begin_capture("s", "replay")
    run(pipe.stop("s"))
    app = create_app(pipe, clips_dir=tmp_path, protected=True)
    with TestClient(app, base_url="http://127.0.0.1") as client:
        assert client.get(PDF).status_code == 403
        client.get("/")
        assert client.get(PDF).status_code == 409
        assert client.post(ROUTE + "/save", json={"revision": state.revision}).is_success
        before = client.get(ROUTE).json()
        assert client.get(PDF + "?lang=xx").status_code == 422
        response = client.get(PDF)
        assert response.headers["content-type"] == "application/pdf"
        assert "attachment" in response.headers["content-disposition"]
        assert "no-store" in response.headers["cache-control"]
        assert response.content.startswith(b"%PDF-")
        doc = PdfReader(BytesIO(response.content))
        assert len(doc.pages) == 1
        assert doc.metadata.title == "Gajar ka halwa"
        assert "/StructTreeRoot" in doc.root_object
        assert not doc.attachments
        text = doc.pages[0].extract_text()
        for phrase in ("Sample text replay", "2½ chamach", "Not specified", "paani wapas"):
            assert phrase in text
        for phrase in ("Jo ghee pehle", "Do chamach ghee", "2 chamach", "Incomplete"):
            assert phrase not in text
        assert client.get(ROUTE).json() == before
        assert client.delete(ROUTE + "?confirmed=true").status_code == 204
        assert client.get(PDF).status_code == 404


@pytest.mark.parametrize(("lang", "title"), [("hi", "पालक चिकन"), ("ur", "پالک چکن")])
def test_localized_cover_and_replacement(tmp_path: Path, lang: Language, title: str) -> None:
    pipe = session("Aaj palak chicken bana rahe hain.", "Do chamach ghee daala.")
    run(pipe.stop("s"))
    with TestClient(create_app(pipe, clips_dir=tmp_path)) as client:
        revision = pipe.load("s")[0].revision
        assert client.post(ROUTE + "/save", json={"revision": revision}).is_success

        def image_bytes() -> bytes:
            doc = PdfReader(BytesIO(client.get(PDF + "?lang=" + lang).content))
            assert doc.metadata.title == title
            assert len(doc.pages) == 1
            return doc.pages[0].images[0].data

        default = image_bytes()
        assert client.put(ROUTE + "/cover", content=(WEB / "kitchen/nihari.webp").read_bytes(),
                          headers={"content-type": "image/webp"}).is_success
        assert image_bytes() != default
        client.delete(ROUTE + "/cover")
        assert image_bytes() == default


def test_incomplete_and_empty(tmp_path: Path) -> None:
    pipe = session()
    with TestClient(create_app(pipe, clips_dir=tmp_path)) as client:
        result = client.post(ROUTE + "/save", json={"revision": 0, "incomplete": True})
        assert result.is_success
        doc = PdfReader(BytesIO(client.get(PDF).content))
        text = doc.pages[0].extract_text()
        assert "Incomplete" in text and "No steps were confirmed" in text
        assert "Ingredients" not in text


def test_long_recipe_and_literal_text() -> None:
    state = session("Do chamach ghee daala.").load("s")[0]
    title = 'Family #recipe[one]'
    steps = [state.steps[0].model_copy(update={"ord": i, "id": f"s{i}", "qty_max": 3.25,
                                              "cue_text": f"Check #{i} before adding."})
             for i in range(1, 49)]
    card = state.model_copy(update={"steps": steps, "dish": title})
    pdf = render(card, {"mode": "import", "status": "saved"}, None, "en")
    pages = PdfReader(BytesIO(pdf)).pages
    assert len(pages) > 2
    text = "\n".join(page.extract_text() for page in pages)
    assert title in text and "2–3¼ chamach" in text
    assert text.count("Add ghee") == 48
    assert text.count("before adding.") == 48
    assert "Check #48" in text
