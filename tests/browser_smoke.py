"""Optional Chromium smoke test. Temporary SQLite, fake mic and deterministic ASR only."""
from __future__ import annotations

import io
import json
import os
import socket
import subprocess
import tempfile
import time
import wave
from collections.abc import Iterator
from contextlib import contextmanager
from pathlib import Path

from playwright.sync_api import Browser, Page, sync_playwright

ROOT = Path(__file__).resolve().parents[1]
SERVER = """
import sys
from pathlib import Path
import uvicorn
from server import imports
from server.app import create_app
from server.asr import SpeechEngine
from server.pipeline import RealPipeline
from server.store import Store
folder = Path(sys.argv[1])
imports.intervals = lambda pcm: [(0, len(pcm)//2)]
engine = SpeechEngine(lambda _: ("Do chamach ghee daala.", "hi"), lambda: lambda b: any(b))
app = create_app(RealPipeline(Store(folder/"recipes.db")), speech=engine,
                 clips_dir=folder/"clips", protected=True)
uvicorn.run(app, host="127.0.0.1", port=int(sys.argv[2]), log_level="warning")
"""


@contextmanager
def server(folder: Path, port: int) -> Iterator[None]:
    python = ROOT / ".venv" / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    proc = subprocess.Popen([str(python), "-c", SERVER, str(folder), str(port)], cwd=ROOT)  # noqa: S603
    try:
        for _ in range(100):
            if proc.poll() is not None:
                raise RuntimeError("Test server exited")
            try:
                with socket.create_connection(("127.0.0.1", port), timeout=.1):
                    break
            except OSError:
                time.sleep(.1)
        yield
    finally:
        proc.terminate()
        proc.wait(timeout=10)


def start(page: Page, url: str) -> None:
    page.goto(url)
    page.wait_for_selector('[value=live]:enabled', state="attached")
    page.click("#record-recipe")


def check_width(page: Page) -> None:
    assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")


def delete(page: Page) -> None:
    page.click("#delete")
    page.keyboard.press("Escape")
    assert page.is_visible("#view-card")
    page.click("#delete")
    page.click("#delete-yes")
    page.wait_for_selector("#record-recipe")
    page.wait_for_selector("#list-empty:text('Your first recipe')")


def download_pdf(page: Page, title: str) -> None:
    page.wait_for_selector("#pdf:enabled")
    assert page.locator("#pdf").evaluate("b => b.offsetHeight >= 44")
    with page.expect_download() as event:
        page.click("#pdf")
    download = event.value
    assert download.suggested_filename == f"Miraaz - {title}.pdf", download.suggested_filename
    assert download.path().read_bytes().startswith(b"%PDF-")
    download.delete()


def typed(browser: Browser, url: str, width: int) -> None:
    page = browser.new_page(viewport={"width": width, "height": 850})
    start(page, url)
    page.check("[value=typed]")
    page.click("#btn-start")
    page.wait_for_selector("#typed-text:enabled")
    page.click("#btn-pause")
    assert page.is_disabled("#typed-text")
    page.click("#btn-pause")
    for line in json.loads((ROOT / "fixtures/halwa.json").read_text("utf-8"))["lines"]:
        if line["source"] == "assistant":
            page.wait_for_selector("#question:visible")
            continue
        page.fill("#typed-text", line["text"])
        page.press("#typed-text", "Enter")
        page.wait_for_function("t=>document.querySelector('#caption').textContent===t",
                               arg=line["text"])
    check_width(page)
    assert "2½" in page.inner_text("#live-card")
    page.click("#btn-stop")
    page.wait_for_selector("#save")
    assert page.is_hidden("#pdf")
    page.click("#save")
    page.wait_for_selector('#view-mode:text("Saved")')
    page.click("#view-back")
    page.locator("#recipes li button").first.click()
    page.wait_for_selector("#view-card .cue")
    if width == 390:
        page.route("**/recipe.pdf?lang=en", lambda route: route.fulfill(status=500), times=1)
        page.click("#pdf")
        page.wait_for_selector("#view-error:visible")
        assert "Could not create" in page.inner_text("#view-error")
    download_pdf(page, "Gajar ka halwa")
    assert page.is_hidden("#view-error")
    page.locator("#view-card summary").first.click()
    text = page.inner_text("#view-card")
    for s in ["2 → 2½", "Do chamach ghee", "Jo ghee pehle", "paani wapas", "Not specified"]:
        assert s in text, text
    check_width(page)
    delete(page)
    page.close()
    print("Typed recipe passed at width", width, flush=True)


def review(browser: Browser, url: str) -> None:
    page = browser.new_page()
    start(page, url)
    page.check("[value=typed]")
    page.click("#btn-start")
    page.wait_for_selector("#typed-text:enabled")
    for phrase in ["Do chamach ghee daala.", "Ab gajar daal ke bhuno.",
                   "Do chamach ghee daala.", "Ghee do nahi dhai chamach tha."]:
        page.fill("#typed-text", phrase)
        page.press("#typed-text", "Enter")
        page.wait_for_function("t=>document.querySelector('#caption').textContent===t", arg=phrase)
    page.click("#btn-stop")
    page.wait_for_selector("#save:text('Save as incomplete')")
    page.locator("#view-card button:text('Step 1')").click()
    page.wait_for_selector("#save:text('Save recipe')")
    assert "2½" in page.inner_text("#view-card")
    page.click("#save")
    page.wait_for_selector('#view-mode:text("Saved")')
    delete(page)
    page.close()
    print("Review target selection passed", flush=True)


def disconnected(browser: Browser, url: str) -> None:
    page = browser.new_page()
    page.add_init_script("""
      window.WebSocket = class extends WebSocket {
        constructor(...args) { super(...args); window.socket = this; }
      }""")
    start(page, url)
    page.check("[value=typed]")
    page.click("#btn-start")
    page.wait_for_selector("#typed-text:enabled")
    page.fill("#typed-text", "Add a cup of milk.")
    page.press("#typed-text", "Enter")
    page.wait_for_selector("#live-card .steps li")
    page.evaluate("window.socket.close()")
    page.wait_for_selector("#recover-list")
    page.click("#recover-list")
    page.locator("#recipes li button").first.click()
    page.wait_for_selector("#save:text('Save as incomplete')")
    assert "milk" in page.inner_text("#view-card")
    delete(page)
    page.close()
    print("Disconnect, return to book and incomplete recovery passed", flush=True)


def microphone(browser: Browser, url: str) -> None:
    page = browser.new_page()
    page.add_init_script("""navigator.mediaDevices.getUserMedia = async () => {
        throw new DOMException('Denied', 'NotAllowedError')
    }""")
    start(page, url)
    page.click("#btn-start")
    page.wait_for_selector("#consent-error:visible")
    assert page.request.get(url + "api/sessions").json() == []
    page.close()
    page = browser.new_page()
    page.add_init_script("""
      const get = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
      window.tracks = [];
      navigator.mediaDevices.getUserMedia = async opt => {
        const stream = await get(opt);
        tracks.push(stream.getAudioTracks()[0]);
        return stream;
      }""")
    start(page, url)
    page.click("#btn-start")
    page.wait_for_selector('#listen-state:text("Listening")')
    page.wait_for_timeout(600)
    page.click("#btn-pause")
    page.wait_for_function("tracks[0].readyState==='ended'")
    page.click("#btn-pause")
    page.wait_for_function("tracks[1]?.readyState==='live'")
    page.wait_for_timeout(600)
    page.click("#btn-stop")
    page.wait_for_selector("#save")
    assert page.evaluate("tracks.every(t=>t.readyState==='ended')")
    assert len(page.request.get(url + "api/sessions").json()) == 1
    delete(page)
    page.close()
    print("Denied permission and synthetic mic pause/resume/stop passed", flush=True)


def android(browser: Browser, url: str) -> None:
    """Check the web side of Android USB capture and document-picker handoff."""
    page = browser.new_page(user_agent="Android MiraazAndroid/1", viewport={"width": 360,
                                                                            "height": 760})
    start(page, url)
    assert "connected computer" in page.inner_text("[data-i18n=computer_consent]")
    assert "connected computer" in page.inner_text("[data-i18n=computer_local]")
    page.click("#btn-start")
    page.wait_for_selector('#listen-state:text("Listening")')
    page.wait_for_timeout(600)
    page.evaluate("""() => {
      Object.defineProperty(document, "hidden", {value:true, configurable:true});
      document.dispatchEvent(new Event("visibilitychange"));
      delete document.hidden;
    }""")
    page.wait_for_selector('#btn-pause:text("Resume")')
    page.click("#btn-stop")
    page.wait_for_selector("#save")
    delete(page)
    page.click("#record-recipe")
    page.check("[value=typed]")
    page.click("#btn-start")
    page.fill("#typed-text", "Do chamach ghee daala.")
    page.press("#typed-text", "Enter")
    page.wait_for_selector("#live-card .steps li")
    page.click("#btn-stop")
    page.click("#save")
    page.wait_for_selector("#pdf:visible")
    with page.expect_download() as event:
        page.click("#pdf")
    pdf = event.value
    assert pdf.url.startswith(url + "api/sessions/") and pdf.url.endswith("/recipe.pdf?lang=en")
    assert pdf.path().read_bytes().startswith(b"%PDF-")
    pdf.delete()
    delete(page)
    page.close()
    fallback = browser.new_page(viewport={"width": 360, "height": 760})
    start(fallback, url + "#miraaz-android")
    assert "connected computer" in fallback.inner_text("[data-i18n=computer_consent]")
    fallback.check("[value=typed]")
    fallback.click("#btn-start")
    fallback.fill("#typed-text", "Do chamach ghee daala.")
    fallback.press("#typed-text", "Enter")
    fallback.wait_for_selector("#live-card .steps li")
    fallback.click("#btn-stop")
    fallback.click("#save")
    fallback.wait_for_selector("#pdf:visible")
    with fallback.expect_download() as event:
        fallback.click("#pdf")
    pdf = event.value
    assert pdf.url.startswith("blob:") and pdf.path().read_bytes().startswith(b"%PDF-")
    pdf.delete()
    delete(fallback)
    fallback.close()
    print("Android storage, mic pause, native and browser PDF downloads passed", flush=True)


def replay(browser: Browser, url: str) -> None:
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((1, 2, 16000, 0, "NONE", "not compressed"))
        wav.writeframes(b"\x00\x02" * 16000)
    page = browser.new_page()
    start(page, url)
    page.check("[value=wav]")
    page.set_input_files("#wav-file", {"name": "test.wav", "mimeType": "audio/wav",
                                      "buffer": buf.getvalue()})
    page.check("[value=yes]")
    page.click("#btn-start")
    page.click("#save")
    page.wait_for_selector('#view-mode:text("Saved")')
    assert "ghee" in page.inner_text("#view-card")
    page.close()


def language_and_covers(browser: Browser, url: str) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 844})
    page.goto(url)
    page.click(".gallery-link")
    for i in range(7):
        page.wait_for_function(
            """n => document.querySelector('#photo-label').textContent.includes(n+' / 7')
                && document.querySelector('#photo-large').naturalWidth > 0""", arg=i + 1)
        page.keyboard.press("ArrowRight")
    page.keyboard.press("Escape")
    for lang in ("hi", "ur", "en"):
        page.select_option("#language", lang)
        page.reload()
        page.wait_for_selector("#record-recipe")
        assert page.get_attribute("html", "lang") == lang
        assert page.get_attribute("html", "dir") == ("rtl" if lang == "ur" else "ltr")
        check_width(page)
    start(page, url)
    page.check("[value=typed]")
    page.click("#btn-start")
    page.wait_for_selector("#typed-text:enabled")
    lines = ["Aaj mutton nihari bana rahe hain.", "Do chamach ghee daala.", "Ab pyaaz bhuno."]
    for lang, line in zip(("en", "hi", "ur"), lines, strict=True):
        page.fill("#typed-text", line)
        page.select_option("#language", lang)
        assert page.input_value("#typed-text") == line
        page.press("#typed-text", "Enter")
        page.wait_for_function("t=>document.querySelector('#caption').textContent===t", arg=line)
    page.click("#btn-stop")
    page.click("#save")
    page.wait_for_selector("#edit-photo:visible")
    assert page.get_attribute("#backdrop", "src") == "kitchen/nihari.webp"
    page.click("#cook")
    page.keyboard.press("ArrowLeft")
    assert "پیاز" in page.inner_text("#guide-step")
    page.keyboard.press("Escape")
    page.click("#edit-photo")
    page.locator("#examples button").first.click()
    page.wait_for_selector("#backdrop[src*='/cover']")
    page.reload()
    page.wait_for_selector("#recipes img[src*='thumbnail=true']")
    page.locator("#recipes li button").first.click()
    page.wait_for_function("document.querySelector('#backdrop').naturalWidth>0")
    assert "/cover" in page.get_attribute("#backdrop", "src")
    download_pdf(page, "مٹن نہاری")
    check_width(page)
    page.locator("#view-card summary").first.click()
    assert lines[1] in page.inner_text("#view-card")
    page.select_option("#language", "en")
    assert lines[1] in page.inner_text("#view-card")
    for width in (320, 390, 768, 1280):
        page.set_viewport_size({"width": width, "height": 850})
        check_width(page)
    page.click("#edit-photo")
    page.click("#remove-photo")
    page.wait_for_selector("#backdrop[src='kitchen/nihari.webp']")
    page.click("#edit-photo")
    page.set_input_files("#file", str(ROOT / "web/kitchen/nihari.webp"))
    page.wait_for_selector("#backdrop[src*='/cover']")
    delete(page)
    page.close()
    print("Languages, gallery, full-size cover, source quotes and cooking view passed", flush=True)


def audio_import(browser: Browser, url: str) -> None:
    page = browser.new_page(viewport={"width": 390, "height": 844}, has_touch=True)
    start(page, url)
    page.check("[value=import]")
    page.select_option("#spoken", "hi")
    page.fill("#dish-name", "Gajar ka halwa")
    page.set_input_files("#recording", {"name": "bad.mp3", "mimeType": "audio/mpeg",
                                        "buffer": b"broken file"})
    page.tap("#btn-start")
    page.wait_for_selector("#consent-error:visible")
    check_width(page)
    buf = io.BytesIO()
    with wave.open(buf, "wb") as wav:
        wav.setparams((2, 2, 44100, 0, "NONE", "not compressed"))
        wav.writeframes(b"\x00\x02" * 88200)
    page.set_input_files("#recording", {"name": "test.wav", "mimeType": "audio/wav",
                                        "buffer": buf.getvalue()})
    page.check("[value=yes]")
    page.tap("#btn-start")
    page.wait_for_selector("#copy-edit:visible")
    page.tap(".transcript summary")
    assert "Imported audio" in page.inner_text(".transcript")
    assert "Do chamach ghee" in page.inner_text(".transcript")
    assert page.is_visible(".transcript button")
    page.tap("#copy-edit")
    page.fill("#edit-title", "Corrected draft")
    page.fill("#edit-text", "Add two cups of milk.\nAdd half a cup of sugar.")
    page.tap("#edit-form .primary")
    page.wait_for_selector('#h-view:text("Corrected draft")')
    page.tap(".transcript summary")
    assert not page.locator(".transcript button").count()
    assert "2 cup" in page.inner_text("#view-card")
    page.tap("#save")
    page.wait_for_selector("#edit-photo:visible")
    page.select_option("#language", "ur")
    check_width(page)
    page.select_option("#language", "en")
    page.tap("#delete")
    page.tap("#delete-yes")
    page.locator("#recipes li button").first.click()
    page.wait_for_selector("#copy-edit:visible")
    delete(page)
    page.close()
    print("Audio import failure, transcript, clip and corrected text copy passed", flush=True)


def written(browser: Browser, url: str) -> None:
    page = browser.new_page(viewport={"width": 320, "height": 780})
    page.goto(url)
    page.wait_for_selector("#import-recipe")
    for language in ("ur", "hi", "en"):
        page.select_option("#language", language)
        page.click("#write-new")
        check_width(page)
        assert page.locator("#writer").evaluate("d => d.scrollWidth <= d.clientWidth")
        if language != "en":
            page.keyboard.press("Escape")
    page.fill("#writer-title", "Home rice")
    page.fill("[name=method]", "Drain the rice")
    page.fill("[name=cue]", "When the grains turn white")
    page.click("#add-step")
    page.locator("[name=method]").last.fill("Soak rice")
    page.locator("[name=amount]").last.fill("2 small bowls")
    page.click("#write-review")
    page.wait_for_selector("#writer-error")
    page.locator("[name=ingredient]").last.fill("rice")
    page.locator("#writer button:text('Move up')").last.click()
    page.click("#write-review")
    page.wait_for_selector("#save")
    assert "Soak rice" in page.locator(".steps > li").first.inner_text()
    page.click("#save")
    download_pdf(page, "Home rice")
    page.click("#write-copy")
    assert page.locator("[name=amount]").first.input_value() == "2 small bowls"
    page.fill("#writer-title", "Rice variation")
    page.check("#unfinished")
    page.click("#write-review")
    page.wait_for_selector("#save:text('Save as incomplete')")
    page.click("#view-back")
    page.wait_for_selector("#search")
    page.select_option("#filter", "saved")
    assert page.locator("#recipes li").count() == 1
    page.fill("#search", "variation")
    page.wait_for_selector("#matches:text('No matching')")
    page.select_option("#filter", "incomplete")
    page.locator("#recipes li button").first.click()
    page.wait_for_selector("#h-view:text('Rice variation')")
    page.click("#delete")
    page.click("#delete-yes")
    page.wait_for_selector("#reset-find")
    page.click("#reset-find")
    page.locator("#recipes li button").first.click()
    page.wait_for_selector("#h-view:text('Home rice')")
    check_width(page)
    delete(page)
    page.close()
    print("Written steps, reorder, copy, PDF and recipe filters passed", flush=True)


def main() -> None:
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    url = f"http://127.0.0.1:{port}/"
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
        folder = Path(tmp)
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"),
                                    args=["--use-fake-device-for-media-stream",
                                          "--use-fake-ui-for-media-stream"])
        with server(folder, port):
            for width in (390, 1280):
                typed(browser, url, width)
            written(browser, url)
            language_and_covers(browser, url)
            review(browser, url)
            disconnected(browser, url)
            microphone(browser, url)
            assert not list(folder.rglob("*.wav"))
            android(browser, url)
            audio_import(browser, url)
            assert not list(folder.rglob("*.wav"))
            replay(browser, url)
        with server(folder, port):
            page = browser.new_page()
            page.goto(url)
            page.locator("#recipes li button").first.click()
            page.locator("#view-card summary").first.click()
            with page.expect_response(lambda r: "/clips/" in r.url) as clip:
                page.locator("#view-card button").first.click()
            assert clip.value.status in (200, 206)
            page.wait_for_selector('#view-card button:text("Stop playback")')
            delete(page)
            assert not list(folder.rglob("*.wav"))
        browser.close()
        print("Synthetic WAV through AudioWorklet, restart, playback and deletion passed")


if __name__ == "__main__":
    main()
