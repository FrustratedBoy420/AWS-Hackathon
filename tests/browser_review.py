"""Check phrase review on a phone with synthetic responses, without starting a model."""
from __future__ import annotations

import os
from pathlib import Path
from urllib.parse import urlsplit

from playwright.sync_api import Route, sync_playwright

WEB = Path(__file__).resolve().parents[1] / "web"
PHRASE = "دو چمچ نمک"
LINE = "Add water. " + PHRASE


def check_review() -> None:
    row = {"session_id": "demo", "dish": "Soup", "started_at": "2026-01-01",
           "mode": "import", "status": "review", "steps": 1}
    evidence = [{"id": str(i), "text": "Stir", "start_ms": 0, "end_ms": 500} for i in range(40)]
    evidence.extend([
        {"id": "a", "text": LINE, "start_ms": 63000, "end_ms": 67000, "clip": True},
        {"id": "a.1", "text": "Add water."}, {"id": "a.2", "text": PHRASE},
        {"id": "b", "text": "and then", "start_ms": 67000, "end_ms": 68000},
    ])
    data: dict = {**row, "history": [], "evidence": evidence, "state": {
        "session_id": "demo", "dish": "Soup", "stopped": True, "clips_allowed": True,
        "questions": [], "pending_utterance_ids": ["a.2", "b"],
        "steps": [{"id": "s1", "action": "add", "ingredient": "water", "ord": 1,
                   "phase": "instruction", "evidence_ids": ["a.1"]}],
    }, "attempts": [
        {"utterance_id": "a.2", "validation": "guard_disagreement", "conflict_field": "unit"},
        {"utterance_id": "b", "rules": {"note": "fragment"}},
    ]}
    api = {"/api/health": {"backend": "Rules"}, "/api/sessions": [row], "/api/sessions/demo": data}

    def serve(route: Route) -> None:
        path = urlsplit(route.request.url).path
        if path in api:
            route.fulfill(json=api[path])
            return
        file = (WEB / (path.lstrip("/") or "index.html")).resolve()
        if file.is_relative_to(WEB) and file.is_file():
            route.fulfill(path=file)
        else:
            route.abort()

    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=os.getenv("CHROMIUM"))
        page = browser.new_page(viewport={"width": 320, "height": 640}, locale="en")
        page.set_default_timeout(4000)
        page.route("**/*", serve)
        page.goto("http://review.test/")
        page.locator("#recipes button").first.click()
        summary = page.locator(".held summary")
        assert "2" in summary.inner_text()
        summary.focus()
        page.keyboard.press("Enter")
        for lang, reason in [("en", "unit"), ("hi", "इकाई"), ("ur", "پیمانے")]:
            page.select_option("#language", lang)
            item = page.locator(".held li").first
            assert reason in item.inner_text()
            assert PHRASE in item.inner_text() and "Add water" not in item.inner_text()
            assert item.locator(".source button").is_visible()
            assert page.evaluate("document.documentElement.scrollWidth <= innerWidth")
            fix = item.get_by_role("button", name=PHRASE)
            fix.click()
            editor = page.locator("#edit-text")
            assert editor.evaluate("e => e === document.activeElement")
            assert editor.evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)") == PHRASE
            assert editor.input_value().endswith(LINE + "\nand then")
            page.wait_for_function("document.querySelector('#edit-text').scrollTop > 0")
            page.keyboard.press("Escape")
            assert fix.evaluate("e => e === document.activeElement")
        data["state"] = {**data["state"], "steps": [], "clips_allowed": False}
        # Repeated words cannot safely be selected by their first occurrence.
        repeated = LINE + " " + PHRASE
        next(e for e in evidence if e["id"] == "a")["text"] = repeated
        data["attempts"][0]["validation"] = {
            "reason": "evidence_not_in_utterance", "detail": "amount_text"}
        data["mode"] = "edited"
        data["evidence"] = [{**e, "clip": False} for e in evidence]
        page.click("#view-back")
        page.locator("#recipes button").first.click()
        page.locator(".held li").first.wait_for(state="visible")
        assert page.locator(".transcript").get_attribute("open") is not None
        page.select_option("#language", "en")
        item = page.locator(".held li").first
        assert "unit" in item.inner_text()
        item.get_by_role("button", name=PHRASE).click()
        editor = page.locator("#edit-text")
        assert editor.evaluate("e => e.value.slice(e.selectionStart,e.selectionEnd)") == repeated
        page.keyboard.press("Escape")
        summary.click()
        page.select_option("#language", "hi")
        page.select_option("#language", "en")
        assert page.locator(".held li").first.is_hidden()
        assert "No reliable steps" in page.inner_text(".method")
        browser.close()


if __name__ == "__main__":
    check_review()
