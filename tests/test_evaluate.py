import asyncio

from scripts.evaluate import evaluate, suite


def test_official_cases_have_denominators_and_no_rules_regression() -> None:
    cases = list(suite())
    assert [sum(c.group == g for c in cases) for g in ("smoke", "control", "pitfall")] == [12, 5, 6]
    results = [asyncio.run(evaluate(c, None)) for c in cases]
    assert all(r.outcome in ("correct", "clarified") for r in results), results


def test_invalid_model_response_is_not_scored_as_a_correct_negative() -> None:
    case = next(c for c in suite() if c.label == "smoke-10")
    result = asyncio.run(evaluate(case, lambda s, u: "bad output"))
    assert result.outcome == "invalid"


def test_silent_wrong_update_is_distinct_from_missed_speech() -> None:
    case = next(c for c in suite() if c.label == "smoke-01")
    wrong = asyncio.run(evaluate(case, None, ["Teen chamach ghee daala."]))
    missed = asyncio.run(evaluate(case, None, [""]))
    assert wrong.outcome == "wrong_write"
    assert missed.outcome == "missed"
