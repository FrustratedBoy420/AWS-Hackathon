"""Spelling and filler variants of the halwa demo, through rules -> reducer -> cue policy.

Each script in fixtures/variants.json copies the halwa lines with only the cook text changed.
The expect blocks are the halwa ones, so a failing script is a real gap, not a fixture edit.
"""

from __future__ import annotations

from typing import Any

import pytest

from tests.harness import Driver, check, load, state_from

VARIANTS = load("variants.json")


def _run_script(script: dict[str, Any]) -> None:
    drv = Driver(state_from({}))
    errs: list[str] = []
    for line in script["lines"]:
        before = drv.state.model_copy(deep=True)
        drv.say(line["text"], line["t_ms"], line["source"], uid=line["id"])
        errs += check(drv, before, line["expect"], line["id"])
    assert not errs, "\n".join(errs)
    assert not drv.rejections


# Known gaps, found by running the scripts. Strict: an unexpected pass fails the suite.
KNOWN_GAPS = {
    "devanagari": "h1: dish None",
    "latin_spelling_variants": "h1: dish 'gaajar ka halwa'",
    "filler_words": "h1: dish 'dekho aaj gajar ka halwa'",
}


def _params() -> list[Any]:
    out: list[Any] = []
    for s in VARIANTS["scripts"]:
        name = s["name"]
        marks = ()
        if name in KNOWN_GAPS:
            marks = (pytest.mark.xfail(strict=True, reason=KNOWN_GAPS[name]),)
        out.append(pytest.param(name, id=name, marks=marks))
    return out


@pytest.mark.parametrize("name", _params())
def test_variant_script_line_by_line(name: str) -> None:
    script = next(s for s in VARIANTS["scripts"] if s["name"] == name)
    _run_script(script)
