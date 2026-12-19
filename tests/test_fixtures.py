"""Fixture tests: the frozen halwa demo and the edge cases, through rules -> reducer -> cue."""

from __future__ import annotations

from typing import Any

import pytest

from tests.harness import Driver, check, load, state_from

HALWA = load("halwa.json")
EDGE = load("edge.json")


def test_halwa_demo_line_by_line() -> None:
    drv = Driver(state_from({}))
    errs: list[str] = []
    for line in HALWA["lines"]:
        before = drv.state.model_copy(deep=True)
        drv.say(line["text"], line["t_ms"], line["source"], uid=line["id"])
        errs += check(drv, before, line["expect"], line["id"])
    assert not errs, "\n".join(errs)
    assert not drv.rejections


def test_halwa_correction_keeps_history() -> None:
    drv = Driver(state_from({}))
    for line in HALWA["lines"]:
        drv.say(line["text"], line["t_ms"], line["source"], uid=line["id"])
    qty = [r for r in drv.revisions if r.step_id == "s1" and r.field == "qty"]
    assert [(r.old_value, r.new_value, r.utterance_id) for r in qty] == [(2.0, 2.5, "h4")]
    assert drv.state.steps[0].evidence_ids == ["h2", "h4"]


@pytest.mark.parametrize("case", EDGE["cases"], ids=[c["id"] for c in EDGE["cases"]])
def test_edge_case(case: dict[str, Any]) -> None:
    drv = Driver(state_from(case["given"]))
    before = drv.state.model_copy(deep=True)
    source = case.get("source", "cook")
    for text in case.get("texts") or [case["text"]]:
        drv.say(text, 60_000, source)
    errs = check(drv, before, case["expect"], case["id"])
    assert not errs, "\n".join(errs)
