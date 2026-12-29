"""Questions never record a step, and English needs the rules guard (QA findings F11, F12, F6).

Proposed by Sachi (QA, Phase 2). Rules-only cases use the fixture driver; agent cases use a stub
agent, so a well-formed proposal is never written just because its format is valid.
"""

from __future__ import annotations

import asyncio
import json
from typing import Any

import pytest

from server.contracts import Utterance
from server.pipeline import RealPipeline
from server.store import Store
from tests.harness import Driver, state_from

GHEE = {"id": "s1", "ord": 1, "kind": "add", "action": "daalna", "ingredient": "ghee", "qty": 2,
        "amount_text": "do", "unit": "chamach", "phase": "completed"}
GAJAR = {"id": "s2", "ord": 2, "kind": "cook", "action": "bhunna", "ingredient": "gajar",
         "phase": "instruction"}
DEMO2: dict[str, Any] = {"steps": [GHEE, GAJAR]}

# The cook asks; nothing is added, completed or corrected. With and without "?", because
# speech recognition often drops it.
QUESTIONS = [
    # Hinglish and Hindi: "kya", question words with a modal ending, "shall I" forms.
    "Doodh daalna zaroori hai kya?",
    "Doodh daalna zaroori hai kya",
    "Kya ghee aur daalna hai",
    "Kya main milk add karun?",
    "Mixer mein pyaaz daalna zaroori hai kya",
    "Doodh kab daalna hai",
    "Kitna doodh daalna hai",
    "Doodh kaise daalna hai",
    "Ghee daal doon",
    "Gajar bhun gayi kya",
    "क्या दूध डालना ज़रूरी है?",
    "दूध कब डालना है",
    "कितना दूध डालना है",
    "दूध डाल दूँ",
    # English, with and without "?".
    "Do I need to add milk?",
    "Do I need to add milk",
    "Do we add milk now",
    "Should I add more ghee",
    "Should I add more ghee?",
    "Should I fry the carrots",
    "Can I add the milk now",
    "Shall I add sugar",
    "Did I add the ghee",
    "Does it need more ghee",
    "Is it time to add milk",
    "How much milk should I add",
]


@pytest.mark.parametrize("text", QUESTIONS)
def test_question_records_nothing(text: str) -> None:
    drv = Driver(state_from(DEMO2))
    before = drv.state.model_copy(deep=True)
    drv.say(text, 60_000)
    assert drv.state.steps == before.steps, f"{text!r} changed the recipe"
    assert drv.revisions == []


# Real statements must still record, so the question check does not swallow them.
STATEMENTS = [
    ("Doodh daal diya.", "doodh", "completed"),
    ("Ab doodh daalo.", "doodh", "instruction"),
    ("Do chamach ghee daala.", "ghee", "completed"),       # "do" here means two
    ("Is mein doodh daalo.", "doodh", "instruction"),     # "is" here means this
    ("Can bhar ke doodh daala.", "doodh", "completed"),   # "can" here is a container
    ("Jitna chahiye utna doodh daalo.", "doodh", "instruction"),
    ("Gajar bhun gayi.", "gajar", "completed"),
    ("दो चम्मच घी डाला।", "ghee", "completed"),
    ("I added two spoons of ghee.", "ghee", "completed"),
    ("Now add the milk.", "doodh", "instruction"),
    ("Don't add sugar. Now add the milk.", "doodh", "instruction"),
    ("I will add milk later.", "doodh", "planned"),
]


@pytest.mark.parametrize(("text", "ingredient", "phase"), STATEMENTS)
def test_statement_still_records(text: str, ingredient: str, phase: str) -> None:
    drv = Driver(state_from(DEMO2))
    drv.say(text, 60_000)
    new = drv.state.steps[2:]
    assert [(s.ingredient, s.phase) for s in new] == [(ingredient, phase)], text


# English negation, hypotheticals, reported speech and another cook record nothing.
ENGLISH_NO_CHANGE = [
    "Don't add sugar.",
    "I did not add any ghee.",
    "I haven't added milk yet.",
    "I won’t add sugar.",
    "We shouldn’t add milk and stir the carrots.",
    "I didnt add two spoons of ghee",
    "Dont add sugar",
    "You cannot add milk yet.",
    "If I had added four onions it would taste different.",
    "My mother asked if she should add ghee.",
    "My neighbour adds two spoons of ghee.",
]


@pytest.mark.parametrize("text", ENGLISH_NO_CHANGE)
def test_english_no_change(text: str) -> None:
    drv = Driver(state_from(DEMO2))
    before = drv.state.model_copy(deep=True)
    drv.say(text, 60_000)
    assert drv.state.steps == before.steps, text
    assert drv.revisions == []


def _utt(uid: str, text: str, t: int = 0) -> Utterance:
    return Utterance(id=uid, session_id="e", seq=int(t / 1000), text=text, start_ms=t,
                     end_ms=t + 1500, source="cook", origin="typed", segment_key=uid)


def _run(agent_json: dict[str, Any], text: str) -> tuple[str | None, Any, Any]:
    p = RealPipeline(Store(":memory:"), lambda s, u: json.dumps(agent_json))

    async def go() -> tuple[str | None, Any]:
        await p.start("e", False)
        deltas = await p.handle_final(_utt("u1", text))
        return deltas[-1].reason, deltas[-1].trace or {}

    reason, trace = asyncio.run(go())
    return reason, trace, p.load("e")


def test_unreadable_english_add_from_agent_is_held() -> None:
    # The rules cannot read this line, so a valid agent "add" has no guard and must wait.
    reason, trace, (state, history) = _run(
        {"op": "add", "quote": "Put in the milk.", "action": "daalna", "ingredient": "doodh",
         "phase": "completed"}, "Put in the milk.")
    assert reason == "guard_disagreement" and trace["conflict_field"] == "missing_guard"
    assert state.steps == [] and history == []
    assert state.pending_utterance_ids == ["u1"]


def test_english_question_add_from_agent_is_not_written() -> None:
    # A misreading agent agrees with nothing: the guard calls it a question.
    reason, _, (state, history) = _run(
        {"op": "add", "quote": "Should I add more ghee", "action": "daalna",
         "ingredient": "ghee", "phase": "completed"}, "Should I add more ghee")
    assert reason == "guard_disagreement"
    assert state.steps == [] and history == []


def test_agent_cannot_record_a_negated_addition() -> None:
    text = "I haven’t added milk yet."
    reason, _, (state, history) = _run(
        {"op": "add", "quote": text, "action": "daalna",
         "ingredient": "doodh", "phase": "completed"}, text)
    assert reason == "guard_disagreement"
    assert state.steps == [] and history == []
    assert state.pending_utterance_ids == ["u1"]
