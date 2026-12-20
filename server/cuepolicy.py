"""Cue-question policy: when to ask how the cook knew a step was ready.

Pure functions. They never mutate their inputs and return new Question objects.
"""

from __future__ import annotations

from server.contracts import Proposal, Question, SessionState, Step

_FEMININE = {"gajar", "dal", "sabzi"}
_MASCULINE = {"pyaaz", "chicken"}

# canonical action -> oblique form used before "se pehle"
_ACTION_OBLIQUE = {
    "daalna": "daalne",
    "bhunna": "bhoonne",
    "bhuno": "bhoonne",
    "bhoonna": "bhoonne",
}


def _next_question_id(state: SessionState) -> str:
    used = {q.id for q in state.questions}
    n = 1
    while f"q{n}" in used:
        n += 1
    return f"q{n}"


def maybe_open(state_after: SessionState, proposal: Proposal, now_ms: int) -> Question | None:
    if proposal.op != "add" or not proposal.transition or proposal.cue_text is not None:
        return None
    steps = state_after.steps
    if len(steps) < 2:
        return None
    new_step, prior = steps[-1], steps[-2]
    if prior.kind != "cook" or prior.cue_text or prior.phase == "planned":
        return None
    if any(q.status in ("open", "asked") for q in state_after.questions):
        return None
    if any(q.target_step_id == new_step.id for q in state_after.questions):
        return None
    return Question(
        id=_next_question_id(state_after),
        kind="cue",
        target_step_id=new_step.id,
        text=question_text(new_step, prior),
        status="open",
        opened_at_ms=now_ms,
    )


def due(
    state: SessionState,
    now_ms: int,
    last_speech_end_ms: int,
    quiet_ms: int = 3000,
    queued_finals: int = 0,
) -> Question | None:
    if queued_finals > 0 or any(q.status == "asked" for q in state.questions):
        return None
    if now_ms - last_speech_end_ms < quiet_ms:
        return None
    for q in state.questions:
        if q.status == "open":
            return q.model_copy(update={"status": "asked", "asked_at_ms": now_ms})
    return None


def expire_stale(state: SessionState, now_ms: int, timeout_ms: int = 30000) -> list[Question]:
    return [
        q.model_copy(update={"status": "expired", "pending_proposal_json": None})
        for q in state.questions
        if q.status == "asked"
        and q.asked_at_ms is not None
        and now_ms - q.asked_at_ms >= timeout_ms
    ]


def expire_all(state: SessionState) -> list[Question]:
    return [
        q.model_copy(update={"status": "expired"})
        for q in state.questions
        if q.status in ("open", "asked")
    ]


def _capitalize(text: str) -> str:
    return text[:1].upper() + text[1:]


def _oblique(action: str) -> str:
    a = action.strip().lower()
    if a in _ACTION_OBLIQUE:
        return _ACTION_OBLIQUE[a]
    if a.endswith("na"):
        return a[:-2] + "ne"
    return a


def _was(ingredient: str | None) -> str:
    if ingredient and ingredient.strip().lower() in _FEMININE:
        return "thi"
    return "tha"


def question_text(new_step: Step, prior_step: Step) -> str:
    before = _oblique(new_step.action) + " se pehle"
    if new_step.ingredient:
        before = f"{new_step.ingredient} {before}"
    prior = prior_step.ingredient or "pichla step"
    return _capitalize(
        f"{before} kaise pata chala ki {prior} taiyaar {_was(prior_step.ingredient)}?"
    )
