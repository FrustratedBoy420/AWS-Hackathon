"""Reducer and adapter tests with hand-written proposals (owner DELIVERY.md M4)."""

from __future__ import annotations

import json
from typing import Any

from server import adapter, reducer
from server.contracts import (
    ApplyResult,
    Proposal,
    Question,
    Rejection,
    SessionState,
    Step,
    Utterance,
)


def utt(text: str, uid: str = "u9", source: str = "cook") -> Utterance:
    return Utterance(id=uid, session_id="t", seq=9, text=text, start_ms=0, end_ms=1000,
                     source=source, origin="typed", segment_key=uid)  # type: ignore[arg-type]


def ghee_state() -> SessionState:
    return SessionState(session_id="t", revision=2, steps=[
        Step(id="s1", ord=1, kind="add", action="daalna", ingredient="ghee", qty=2,
             amount_text="do", unit="chamach", evidence_ids=["u1"]),
        Step(id="s2", ord=2, kind="cook", action="bhunna", ingredient="gajar",
             phase="instruction", evidence_ids=["u2"]),
    ])


def prop(u: Utterance, st: SessionState, **kw: Any) -> Proposal:
    return Proposal.model_validate({"utterance_id": u.id, "base_revision": st.revision,
                                    "evidence_span": u.text, **kw})


def ok(res: ApplyResult | Rejection) -> ApplyResult:
    assert isinstance(res, ApplyResult), res
    return res


def test_correction_then_reversal_keeps_both_revisions() -> None:
    st = ghee_state()
    u1 = utt("woh do nahi, dhai chamach tha", "u3")
    r1 = ok(reducer.apply(st, u1, prop(u1, st, op="correct", target_step_id="s1", qty=2.5,
                                       amount_text="dhai", unit="chamach")))
    u2 = utt("nahi, do hi chamach tha", "u4")
    r2 = ok(reducer.apply(r1.state, u2, prop(u2, r1.state, op="correct", target_step_id="s1",
                                             qty=2, amount_text="do", unit="chamach")))
    qty = [r for r in r1.revisions + r2.revisions if r.field == "qty"]
    assert [(r.old_value, r.new_value) for r in qty] == [(2.0, 2.5), (2.5, 2.0)]
    assert r2.state.steps[0].qty == 2 and r2.state.steps[1] == st.steps[1]
    assert r2.state.revision == 4


def test_apply_is_pure() -> None:
    st = ghee_state()
    snapshot = st.model_dump()
    u = utt("dhai chamach")
    ok(reducer.apply(st, u, prop(u, st, op="correct", target_step_id="s1", qty=2.5)))
    assert st.model_dump() == snapshot


def test_stale_proposal_is_rejected() -> None:
    st = ghee_state()
    u = utt("dhai chamach")
    p = prop(u, st, op="correct", target_step_id="s1", qty=2.5).model_copy(
        update={"base_revision": 1})
    res = reducer.apply(st, u, p)
    assert isinstance(res, Rejection) and res.reason == "stale_revision"


def test_evidence_must_be_in_utterance() -> None:
    st = ghee_state()
    u = utt("dhai chamach")
    p = prop(u, st, op="correct", target_step_id="s1", qty=2.5).model_copy(
        update={"evidence_span": "teen chamach"})
    res = reducer.apply(st, u, p)
    assert isinstance(res, Rejection) and res.reason == "evidence_not_in_utterance"


def test_unknown_target_and_assistant_source() -> None:
    st = ghee_state()
    u = utt("dhai chamach")
    res = reducer.apply(st, u, prop(u, st, op="correct", target_step_id="s7", qty=2.5))
    assert isinstance(res, Rejection) and res.reason == "unknown_target"
    a = utt("dhai chamach", source="assistant")
    res = reducer.apply(st, a, prop(a, st, op="add", ingredient="ghee"))
    assert isinstance(res, Rejection) and res.reason == "assistant_source"


def test_same_words_under_new_id_add_again() -> None:
    st = SessionState(session_id="t")
    u1, u2 = utt("Do chamach ghee daala.", "u1"), utt("Do chamach ghee daala.", "u2")
    r1 = ok(reducer.apply(st, u1, prop(u1, st, op="add", ingredient="ghee", qty=2)))
    r2 = ok(reducer.apply(r1.state, u2, prop(u2, r1.state, op="add", ingredient="ghee", qty=2)))
    assert len(r2.state.steps) == 2  # duplicates are dropped by segment_key upstream, not here


def test_planned_step_completes_once() -> None:
    st = SessionState(session_id="t")
    u1 = utt("Doodh baad mein daalenge.", "u1")
    r1 = ok(reducer.apply(st, u1, prop(u1, st, op="add", ingredient="doodh", phase="planned")))
    u2 = utt("Doodh daal diya.", "u2")
    r2 = ok(reducer.apply(r1.state, u2, prop(u2, r1.state, op="add", ingredient="doodh",
                                             phase="completed")))
    assert len(r2.state.steps) == 1 and r2.state.steps[0].phase == "completed"
    assert r2.state.steps[0].evidence_ids == ["u1", "u2"]


def test_skip_keeps_cue_unknown() -> None:
    st = ghee_state()
    st.questions.append(Question(id="q1", kind="cue", target_step_id="s2", text="?",
                                 status="asked"))
    u = utt("Pata nahi")
    r = ok(reducer.apply(st, u, prop(u, st, op="answer", question_id="q1", note="skip")))
    assert r.state.questions[0].status == "skipped" and r.state.steps[1].cue_text is None


# --- adapter: model output in the owner schema ---

H4 = "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha."


def model(**kw: Any) -> str:
    return json.dumps(kw)


def test_adapter_maps_named_correction() -> None:
    st = ghee_state()
    p = adapter.from_model(model(op="correct", quote=H4, entry_id="e1", amount_text="dhai",
                                 unit="chamach"), st, utt(H4))
    assert isinstance(p, Proposal)
    assert (p.target_step_id, p.qty, p.unit, p.decided_by) == ("s1", 2.5, "chamach", "agent")
    assert isinstance(reducer.apply(st, utt(H4), p), ApplyResult)


def test_adapter_rejects_bad_outputs() -> None:
    st = ghee_state()
    u = utt(H4)
    cases = {
        "": "unexpected_output",
        "not json": "unexpected_output",
        model(op="correct", quote=H4, entry_id="e9", amount_text="dhai", unit="chamach"):
            "unknown_target",
        model(op="correct", quote="teen chamach", entry_id="e1", amount_text="teen",
              unit="chamach"): "evidence_not_in_utterance",
        model(op="correct", quote=H4, entry_id="e1", amount_text="teen", unit="chamach"):
            "evidence_not_in_utterance",
        model(op="correct", quote=H4, entry_id="e1", amount_text="dhai", unit="chamach",
              extra=1): "unexpected_output",
        model(op="answer", quote=H4, question_id="q1", cue_text="dhai chamach"):
            "unknown_question",
    }
    for raw, reason in cases.items():
        res = adapter.from_model(raw, st, u)
        assert isinstance(res, Rejection) and res.reason == reason, (raw, res)
