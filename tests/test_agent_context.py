"""Agent context bundle: prompt, per-turn context and narrowed output schema (T21)."""

from __future__ import annotations

import json

import pytest

from server import agent_context as ac
from server.contracts import Question, SessionState, Step, Utterance
from tests.harness import load


def state() -> SessionState:
    return SessionState(session_id="t", dish="gajar ka halwa", steps=[
        Step(id="s1", ord=1, kind="add", action="daalna", ingredient="ghee", qty=2,
             amount_text="do", unit="chamach"),
        Step(id="s2", ord=2, kind="cook", action="bhunna", ingredient="gajar",
             phase="instruction"),
    ], questions=[Question(id="q1", kind="cue", target_step_id="s2", text="Kab?",
                           status="asked")])


def utt(text: str) -> Utterance:
    return Utterance(id="u1", session_id="t", seq=1, text=text, start_ms=0, end_ms=1,
                     source="cook", origin="typed", segment_key="u1")


def test_no_fixture_sentence_reaches_the_model() -> None:
    texts = [ln["text"] for ln in load("halwa.json")["lines"]]
    for case in load("edge.json")["cases"]:
        texts += case.get("texts") or [case["text"]]
    prompt = ac.SYSTEM_PROMPT.casefold()
    leaked = [t for t in texts if t.rstrip(".?").casefold() in prompt]
    assert leaked == []


def test_context_uses_entry_ids_and_live_questions() -> None:
    msg = json.loads(ac.user_message(state(), utt("Haan")))
    assert [e["entry_id"] for e in msg["entries"]] == ["e1", "e2"]
    assert msg["entries"][0]["amount_text"] == "do" and "qty" not in msg["entries"][0]
    assert msg["open_questions"] == [
        {"question_id": "q1", "kind": "cue", "text": "Kab?", "about_entry": "e2"}]
    assert msg["sentence"] == "Haan"


def test_schema_narrows_ids() -> None:
    sch = ac.response_schema(state())
    ops = {b["properties"]["op"]["const"]: b for b in sch["oneOf"]}
    assert set(ops) == {"add", "correct", "answer", "clarify", "no_change"}
    assert ops["correct"]["properties"]["entry_id"] == {"enum": ["e1", "e2"]}
    assert ops["answer"]["properties"]["question_id"] == {"enum": ["q1"]}
    assert "$schema" not in sch


def test_schema_drops_impossible_ops() -> None:
    sch = ac.response_schema(SessionState(session_id="t"))
    ops = {b["properties"]["op"]["const"] for b in sch["oneOf"]}
    assert ops == {"add", "clarify", "no_change"}
    clarify = next(b for b in sch["oneOf"] if b["properties"]["op"]["const"] == "clarify")
    assert "entry_id" not in clarify["properties"]


def test_schema_accepts_and_rejects() -> None:
    jsonschema = pytest.importorskip("jsonschema")
    sch = ac.response_schema(state())
    good = {"op": "correct", "quote": "dhai chamach", "entry_id": "e1", "amount_text": "dhai",
            "unit": "chamach"}
    jsonschema.validate(good, sch)
    for bad in ({**good, "entry_id": "e9"}, {**good, "extra": 1},
                {"op": "answer", "quote": "x", "question_id": "q7", "cue_text": "x"}):
        with pytest.raises(jsonschema.ValidationError):
            jsonschema.validate(bad, sch)
