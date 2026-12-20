"""Imported Hindi and Hinglish should keep the cook's words as evidence."""

import asyncio
import json

import pytest

from server import lexicon, rules
from server.contracts import SessionState
from server.pipeline import RealPipeline
from server.store import Store
from tests.test_agent_context import utt


@pytest.mark.parametrize("line", [
    "एक चम्मच नमक न डालें।",
    "चीनी ना डालो।",
    "dahi na daalo",
    "दूध न\u200dहीं डाला।",
])
def test_negative_never_becomes_an_add(line: str) -> None:
    result = rules.propose(SessionState(session_id="t"), utt(line))
    assert result and result.op == "no_change" and result.note == "negation"


@pytest.mark.parametrize("action", ["लिए", "लिये", "liye", "liya"])
def test_literal_prep_action_agrees_with_guard(action: str) -> None:
    line = utt(f"मैंने तीन आलू {action}।")
    raw = json.dumps(dict(op="add", action=action, quote=line.text, phase="completed",
                          ingredient="आलू", amount_text="तीन"))
    pipeline = RealPipeline(Store(":memory:"), lambda s, u: raw)
    asyncio.run(pipeline.start("t", False))
    asyncio.run(pipeline.handle_final(line))
    state, history = pipeline.load("t")
    assert [(s.kind, s.action, s.qty) for s in state.steps] == [("prep", "lena", 3)]
    assert history[-1].decided_by == "agent"


@pytest.mark.parametrize("purpose", ["के लिए", "के लिये", "ke liye"])
def test_purpose_is_not_a_prep_action(purpose: str) -> None:
    result = rules.propose(SessionState(session_id="t"), utt(f"दो टमाटर {purpose}"))
    assert result is None


@pytest.mark.parametrize(("text", "qty", "unit", "ingredient"), [
    ("१.५कप दूध डालें।", 1.5, "cup", "doodh"),
    ("250gm प्\u200cयाज़ डालो।", 250, "gram", "pyaaz"),
    ("२चम्मच तेल डालो", 2, "chamach", "tel"),
])
def test_compact_measures_keep_literal_evidence(
    text: str, qty: float, unit: str, ingredient: str,
) -> None:
    store = Store(":memory:")
    pipeline = RealPipeline(store)
    asyncio.run(pipeline.start("t", False))
    asyncio.run(pipeline.handle_final(utt(text)))
    state, _ = pipeline.load("t")
    assert [(s.qty, s.unit, s.ingredient) for s in state.steps] == [(qty, unit, ingredient)]
    assert store.evidence("t")[0].text == text


def test_unknown_suffix_and_fraction_cannot_be_read_as_measure() -> None:
    assert lexicon.tokens("12cupsized") == ["12cupsized"]
    assert rules.propose(SessionState(session_id="t"), utt("1/2कप दूध डालें")) is None


@pytest.mark.parametrize(("text", "action"), [
    ("दूध उबालें", "ubalna"),
    ("पालक काटिए", "kaatna"),
    ("अदरक पीसिए", "peesna"),
])
def test_polite_hindi_cooking_commands(text: str, action: str) -> None:
    result = rules.propose(SessionState(session_id="t"), utt(text))
    assert result and (result.op, result.action, result.phase) == ("add", action, "instruction")
