"""Pitfall fixture tests (T22): same pattern as the edge cases in test_fixtures.py."""

from __future__ import annotations

from typing import Any

import pytest

from tests.harness import Driver, check, load, state_from

PITFALLS = load("pitfalls.json")

# Known failures: expected state follows AGENTS.md and the owner contract; code does not yet.
# strict=True turns an unexpected pass into a failure, so remove an id once it is fixed.
KNOWN_FAILURES: dict[str, str] = {
    "pit_question_no_punct": (
        "rules read a question without '?' as an add instruction "
        "(rule 5: no addition from a question)"
    ),
    "pit_duplicate_segment": (
        "an identical final segment is added twice; "
        "no duplicate guard in rules or reducer (rule 5)"
    ),
}


def _params() -> list[Any]:
    out: list[Any] = []
    for c in PITFALLS["cases"]:
        marks = []
        if c["id"] in KNOWN_FAILURES:
            marks.append(pytest.mark.xfail(strict=True, reason=KNOWN_FAILURES[c["id"]]))
        out.append(pytest.param(c, id=c["id"], marks=marks))
    return out


@pytest.mark.parametrize("case", _params())
def test_pitfall_case(case: dict[str, Any]) -> None:
    drv = Driver(state_from(case["given"]))
    before = drv.state.model_copy(deep=True)
    source = case.get("source", "cook")
    for text in case.get("texts") or [case["text"]]:
        drv.say(text, 60_000, source)
    errs = check(drv, before, case["expect"], case["id"])
    assert not errs, "\n".join(errs)
