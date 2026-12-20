"""The only code that decides how a proposal changes session state.

apply() is pure: it never mutates its input. It validates the proposal against the utterance and
the current state, then returns a new state with append-only revision rows, or a Rejection.
"""

from __future__ import annotations

import re

from server.contracts import (
    ApplyResult,
    Proposal,
    Question,
    Rejection,
    RejectReason,
    Revision,
    SessionState,
    Step,
    Utterance,
)

_WS = re.compile(r"\s+")
_LIVE_Q = ("open", "asked")


def _norm(text: str) -> str:
    return _WS.sub(" ", text).strip().casefold()


def _reject(utt: Utterance, reason: RejectReason, detail: str = "") -> Rejection:
    return Rejection(utterance_id=utt.id, reason=reason, detail=detail)


def _step(state: SessionState, step_id: str | None) -> Step | None:
    return next((s for s in state.steps if s.id == step_id), None)


def _question(state: SessionState, question_id: str | None) -> Question | None:
    return next((q for q in state.questions if q.id == question_id), None)


def _next_id(prefix: str, ids: list[str]) -> str:
    nums = [int(i[1:]) for i in ids if i[:1] == prefix and i[1:].isdigit()]
    return f"{prefix}{max(nums, default=0) + 1}"


def validate(state: SessionState, utt: Utterance, p: Proposal) -> Rejection | None:
    if utt.source == "assistant":
        return _reject(utt, "assistant_source")
    if state.stopped:
        return _reject(utt, "session_stopped")
    if p.utterance_id != utt.id:
        return _reject(utt, "missing_field", "proposal is for another utterance")
    if p.base_revision != state.revision:
        return _reject(utt, "stale_revision", f"{p.base_revision} != {state.revision}")
    if p.op != "no_change" and _norm(p.evidence_span) not in _norm(utt.text):
        return _reject(utt, "evidence_not_in_utterance")
    if p.qty is not None and p.qty_max is not None and p.qty_max < p.qty:
        return _reject(utt, "contradiction", "range maximum below minimum")
    if p.op == "add" and not (p.ingredient or p.action or p.dish):
        return _reject(utt, "missing_field", "add needs an ingredient, action or dish")
    if p.op == "correct":
        if _step(state, p.target_step_id) is None:
            return _reject(utt, "unknown_target", str(p.target_step_id))
        target = _step(state, p.target_step_id)
        if target and target.unit and p.unit and target.unit != p.unit:
            return _reject(utt, "contradiction", "correction changes unit")
        if p.qty is None and p.amount_text is None and p.unit is None and p.ingredient is None:
            return _reject(utt, "missing_field", "correct changes nothing")
    if p.op == "answer":
        q = _question(state, p.question_id)
        if q is None or q.status not in _LIVE_Q:
            return _reject(utt, "unknown_question", str(p.question_id))
        if q.kind == "cue" and p.note != "skip" and not p.cue_text:
            return _reject(utt, "missing_field", "answer needs cue_text or note skip")
    if p.op == "clarify" and not p.clarify_text:
        return _reject(utt, "missing_field", "clarify needs clarify_text")
    return None


def apply(state: SessionState, utt: Utterance, p: Proposal, *,
          review: bool = False) -> ApplyResult | Rejection:
    if review:
        # Only the selected held proposal can be resolved after capture. Run normal
        # validation on an isolated copy. Never resume capture or reopen other questions.
        draft = state.model_copy(deep=True)
        q = _question(draft, p.question_id)
        if (not state.stopped or not q or q.status != "expired" or not q.pending_proposal_json
                or p.note != "confirmed" or p.op not in ("answer", "correct", "add")):
            return _reject(utt, "unknown_question")
        q.status = "asked"
        draft.stopped = False
        result = apply(draft, utt, p)
        if isinstance(result, ApplyResult):
            result.state.stopped = True
        return result
    rej = validate(state, utt, p)
    if rej is not None:
        return rej
    new = state.model_copy(deep=True)
    if utt.id in new.pending_utterance_ids:
        new.pending_utterance_ids.remove(utt.id)
    if p.op == "no_change":
        cq = _question(new, p.question_id)
        if cq is None or cq.kind != "clarify" or cq.status not in _LIVE_Q:
            return ApplyResult(state=new)

    rev = new.revision + 1
    pj = p.model_dump_json()
    evidence = [utt.id, *[e for e in p.evidence_ids if e != utt.id]]
    revs: list[Revision] = []
    opened: Question | None = None

    Val = str | float | None

    def log(field: str, step_id: str | None, old: Val, val: Val) -> None:
        revs.append(Revision(rev=rev, op=p.op, step_id=step_id, field=field, old_value=old,
                             new_value=val, utterance_id=utt.id, decided_by=p.decided_by,
                             proposal_json=pj))

    def touch(step: Step) -> None:
        step.evidence_ids.extend(e for e in evidence if e not in step.evidence_ids)

    if p.op == "add":
        planned = [s for s in new.steps if s.phase == "planned" and s.ingredient == p.ingredient]
        if p.phase == "completed" and p.ingredient and planned:
            if len(planned) > 1 or any(
                getattr(p, k) is not None and getattr(planned[0], k) is not None
                and getattr(p, k) != getattr(planned[0], k) for k in ("unit", "qty", "qty_max")
            ):
                return _reject(utt, "contradiction", "ambiguous plan completion")
        if p.dish and not p.ingredient and not p.action:
            log("dish", None, new.dish, p.dish)
            new.dish = p.dish
        elif p.phase == "completed" and p.ingredient and len(planned) == 1:
            s = planned[0]
            log("phase", s.id, s.phase, "completed")
            s.phase = "completed"
            for f in ("qty", "qty_max", "amount_text", "unit"):
                val = getattr(p, f)
                if val is not None and getattr(s, f) is None:
                    log(f, s.id, None, val)
                    setattr(s, f, val)
            touch(s)
        else:
            sid = _next_id("s", [s.id for s in new.steps])
            s = Step(id=sid, ord=len(new.steps) + 1, kind=p.step_kind or "add",
                     action=p.action or "daalna", ingredient=p.ingredient, qty=p.qty,
                     qty_max=p.qty_max, amount_text=p.amount_text, unit=p.unit, phase=p.phase,
                     cue_text=p.cue_text, cue_utterance_id=utt.id if p.cue_text else None,
                     evidence_ids=list(evidence))
            new.steps.append(s)
            log("step", sid, None, sid)

    elif p.op == "correct":
        tgt = _step(new, p.target_step_id)
        if tgt is None:  # checked in validate
            return _reject(utt, "unknown_target")
        changes: dict[str, str | float | None] = {}
        for f in ("ingredient", "qty", "amount_text", "unit"):
            val = getattr(p, f)
            if val is not None and val != getattr(tgt, f):
                changes[f] = val
        if p.qty is not None and p.qty_max != tgt.qty_max:
            changes["qty_max"] = p.qty_max  # an exact new amount replaces a range
        for f, val in changes.items():
            log(f, tgt.id, getattr(tgt, f), val)
            setattr(tgt, f, val)
        if changes:
            touch(tgt)

    elif p.op == "answer":
        q = _question(new, p.question_id)
        if q is None:  # checked in validate
            return _reject(utt, "unknown_question")
        target = _step(new, q.target_step_id)
        old_status = q.status
        if q.kind == "cue" and p.note != "skip" and p.cue_text and target is not None:
            log("cue_text", target.id, target.cue_text, p.cue_text)
            target.cue_text = p.cue_text
            target.cue_utterance_id = utt.id
            touch(target)
            q.status = "answered"
            q.answer_utterance_id = utt.id
        else:
            q.status = "skipped" if p.note == "skip" else "answered"
            q.answer_utterance_id = utt.id
        log("question", q.target_step_id, f"{q.id} {old_status}", f"{q.id} {q.status}")

    elif p.op == "clarify":
        qid = _next_id("q", [q.id for q in new.questions])
        opened = Question(id=qid, kind="clarify", target_step_id=p.target_step_id,
                          text=p.clarify_text or "", options=list(p.clarify_options),
                          pending_proposal_json=pj, status="open", opened_at_ms=utt.end_ms)
        new.questions.append(opened)
        log("question", p.target_step_id, None, f"{qid} open")

    # A proposal that resolves a clarify question closes it.
    if p.op in ("add", "correct", "no_change") and p.question_id:
        cq = _question(new, p.question_id)
        if cq is not None and cq.kind == "clarify" and cq.status in _LIVE_Q:
            log("question", cq.target_step_id, f"{cq.id} {cq.status}", f"{cq.id} answered")
            cq.status = "answered"
            cq.answer_utterance_id = utt.id

    if not revs:
        return ApplyResult(state=state.model_copy(deep=True))
    new.revision = rev
    return ApplyResult(state=new, revisions=revs, opened_question=opened)
