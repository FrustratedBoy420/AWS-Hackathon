"""Render a saved recipe locally, exposing only its cookbook fields and cover."""
from __future__ import annotations

import asyncio
import io
import json
import tempfile
from functools import cache
from pathlib import Path
from typing import Literal

import typst
from fastapi import APIRouter, HTTPException, Response
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont

from server.contracts import SessionState, Step
from server.store import Store

WEB = Path(__file__).resolve().parents[1] / "web"
TEMPLATE = Path(__file__).with_name("recipe.typ")
Language = Literal["en", "hi", "ur"]


@cache
def _fonts() -> tuple[bytes, ...]:
    """Only cache public typefaces. Typst needs static sfnt rather than WOFF2."""
    fonts = []
    for path in sorted((WEB / "fonts").glob("*.woff2")):
        if "italic" in path.name:
            continue
        font = TTFont(path)
        if "fvar" in font:
            font = instantiateVariableFont(font, {"wght": 400}, updateFontNames=True)
        font.flavor = None
        buf = io.BytesIO()
        font.save(buf)
        fonts.append(buf.getvalue())
    return tuple(fonts)


def _number(n: float) -> str:
    whole = int(n)
    fraction = {0.25: "¼", 0.5: "½", 0.75: "¾"}.get(n - whole)
    if fraction:
        return (str(whole) if whole else "") + fraction
    return str(whole) if n == whole else str(n)


def _step(step: Step, terms: dict[str, str], lang: Language, written: bool) -> dict[str, str]:
    def term(key: str | None) -> str:
        return terms.get(key, key) if key else ""

    if written:
        return {"item": step.ingredient or "", "amount": step.amount_text or terms["unknown"],
                "method": step.action, "phase": terms[step.phase],
                "cue": step.cue_text or "", "num": f"{step.ord:02}"}

    item = term("spinach" if step.ingredient == "palak" else step.ingredient)
    verb = term(step.action)
    words = (verb, item) if lang == "en" else (item, verb)
    value = step.amount_text or terms["unknown"]
    if step.qty is not None:
        value = _number(step.qty)
        if step.qty_max is not None:
            value += "–" + _number(step.qty_max)
        if lang == "ur":
            value = "\u2066" + value + "\u2069"
    return {"item": item.capitalize() if lang == "en" else item,
            "amount": f"{value} {term(step.unit)}".strip(),
            "method": " ".join(words).strip(), "phase": term(step.phase),
            "cue": step.cue_text or "", "num": f"{step.ord:02}"}


def render(state: SessionState, info: dict[str, object], cover: bytes | None,
           lang: Language) -> bytes:
    translations: dict[str, list[str]] = json.loads((WEB / "recipe-terms.json").read_bytes())
    index = ("en", "hi", "ur").index(lang)
    terms = {k: v[index] for k, v in translations.items()}
    title = state.dish or terms["untitled"]
    photo = ""
    written = info["mode"] == "written"
    for key in ("palak", "nihari", "dish"):
        if title.strip().casefold() in {s.casefold() for s in translations[key]}:
            if not written:
                title = terms[key]
            if key != "dish":
                photo = key
            break
    # Never interpolate recipe values into Typst source or use a dish name as a path.
    with tempfile.TemporaryDirectory(prefix="miraaz-pdf-") as tmp:
        root = Path(tmp)
        for i, font in enumerate(_fonts()):
            (root / f"{i}.ttf").write_bytes(font)
        if cover:
            photo = "cover.jpg"
            (root / photo).write_bytes(cover)
        elif photo:
            photo += ".webp"
            (root / photo).write_bytes((WEB / "kitchen" / photo).read_bytes())
        payload = {"title": title, "lang": lang, "terms": terms, "photo": photo,
                   "incomplete": info["status"] == "incomplete", "sample": info["mode"] == "replay",
                   "steps": [_step(step, terms, lang, written) for step in state.steps]}
        inputs = {"recipe": json.dumps(payload, ensure_ascii=False),
                  "flower": (WEB / "flower.svg").read_text("utf-8"),
                  "vine": (WEB / "vine.svg").read_text("utf-8")}
        source = root / "recipe.typ"
        source.write_bytes(TEMPLATE.read_bytes())
        return typst.compile(source, root=root, font_paths=[root],
                             ignore_system_fonts=True, sys_inputs=inputs, pdf_tags=True)


def routes(store: Store) -> APIRouter:
    router = APIRouter()
    slot = asyncio.Semaphore(1)

    @router.get("/api/sessions/{sid}/recipe.pdf")
    async def download(sid: str, lang: Language = "en") -> Response:
        async with slot:
            try:
                info = store.details(sid)
                if not info["saved_at"]:
                    raise HTTPException(409, "Save the recipe before exporting")
                state = store.load_state(sid)
                cover = store.cover(sid, False)
            except KeyError:
                raise HTTPException(404, "Recipe not found") from None
            try:
                pdf = await asyncio.to_thread(render, state, info, cover, lang)
            except typst.TypstError:
                raise HTTPException(500, "Could not create the recipe PDF") from None
            return Response(pdf, media_type="application/pdf", headers={
                "Content-Disposition": 'attachment; filename="Miraaz-recipe.pdf"',
                "Cache-Control": "private, no-store", "X-Content-Type-Options": "nosniff",
            })

    return router
