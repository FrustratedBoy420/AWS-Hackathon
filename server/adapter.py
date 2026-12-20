"""Turn one raw Strands agent output into a Proposal, or reject it.

The model emits the owner schema (contracts.ModelProposal). Code binds the utterance id, the base
revision and the evidence. Every value the model gives must be traceable to the utterance or to
an id the app offered; otherwise the output is rejected and nothing is written.
"""

from __future__ import annotations

from pydantic import TypeAdapter, ValidationError

from server import lexicon as lx
from server import rules
from server.contracts import (
    ModelAdd,
    ModelAnswer,
    ModelClarify,
    ModelCorrect,
    ModelProposal,
    Proposal,
    Rejection,
    RejectReason,
    SessionState,
    StepKind,
    Utterance,
    step_id_for,
)

_PARSER: TypeAdapter[ModelProposal] = TypeAdapter(ModelProposal)
_INGREDIENTS = set(lx.INGREDIENTS.values())
_UNITS = set(lx.UNITS.values())


def _norm(text: str) -> str:
    return " ".join(lx.normalize(text).split())


def _in(part: str, whole: str) -> bool:
    p = _norm(part)
    return bool(p) and f" {p} " in f" {_norm(whole)} "


def _canon_ingredient(name: str | None) -> str | None:
    if name is None:
        return None
    toks = lx.tokens(name)
    return next((t for t in toks if t in _INGREDIENTS), _norm(name))


def _canon_unit(unit: str | None) -> str | None:
    if unit is None:
        return None
    toks = lx.tokens(unit)
    return next((t for t in toks if t in _UNITS), _norm(unit))


def _kind(action: str) -> tuple[str, StepKind]:
    if rules.is_reserve_phrase(action):
        return "reserve", "prep"
    toks = lx.tokens(action)
    verb, kind = rules.primary_verb(toks)
    if verb:
        return verb, kind
    return (toks[0] if toks else _norm(action)), "add"


def from_model(raw: str, state: SessionState, utt: Utterance) -> Proposal | Rejection:
    def rej(reason: RejectReason, detail: str = "") -> Rejection:
        return Rejection(utterance_id=utt.id, reason=reason, detail=detail)

    if not raw or not raw.strip():
        return rej("unexpected_output", "empty")
    try:
        m = _PARSER.validate_json(raw)
    except ValidationError as exc:
        return rej("unexpected_output", f"{exc.error_count()} schema errors")
    if not m.quote.strip() or m.quote not in utt.text:
        return rej("evidence_not_in_utterance", "quote")
    transition = any(t in lx.TRANSITION for t in lx.tokens(utt.text))
    base = {"utterance_id": utt.id, "base_revision": state.revision, "evidence_span": m.quote,
            "decided_by": "agent", "transition": transition}

    if isinstance(m, ModelAdd):
        amt = None
        unit = _canon_unit(m.unit)
        if m.amount_text is not None:
            if not _in(m.amount_text, utt.text):
                return rej("evidence_not_in_utterance", "amount_text")
            literal = _norm(m.amount_text)
            if literal in {"a", "an"}:
                # An article denotes one only when the cook also said the measure.
                words = lx.tokens(utt.text)
                if not unit or not any(
                    word == literal and following == unit
                    for word, following in zip(words, words[1:], strict=False)
                ):
                    return rej("evidence_not_in_utterance", "article and unit")
            amt = rules.parse_amount(m.amount_text, unit)
        if m.cue_text is not None and not _in(m.cue_text, utt.text):
            return rej("evidence_not_in_utterance", "cue_text")
        action, kind = _kind(m.action)
        return Proposal.model_validate({
            **base, "op": "add", "ingredient": _canon_ingredient(m.ingredient), "action": action,
            "step_kind": kind, "phase": m.phase, "amount_text": m.amount_text,
            "qty": amt.qty if amt else None, "qty_max": amt.qty_max if amt else None,
            "unit": unit or (amt.unit if amt else None), "cue_text": m.cue_text})

    if isinstance(m, ModelCorrect):
        cid = step_id_for(m.entry_id)
        if not m.entry_id.startswith("e") or all(s.id != cid for s in state.steps):
            return rej("unknown_target", m.entry_id)
        if not _in(m.amount_text, utt.text):
            return rej("evidence_not_in_utterance", "amount_text")
        amt = rules.parse_amount(m.amount_text)
        if amt is None or amt.qty is None:
            return rej("missing_field", "amount_text is not a number")
        return Proposal.model_validate({
            **base, "op": "correct", "target_step_id": cid, "qty": amt.qty,
            "qty_max": amt.qty_max, "amount_text": m.amount_text,
            "unit": _canon_unit(m.unit) or amt.unit})

    if isinstance(m, ModelAnswer):
        q = next((x for x in state.questions if x.id == m.question_id), None)
        if q is None or q.status not in ("open", "asked"):
            return rej("unknown_question", m.question_id)
        if m.cue_text not in utt.text:
            return rej("evidence_not_in_utterance", "cue_text")
        return Proposal.model_validate({**base, "op": "answer", "question_id": q.id,
                                        "cue_text": m.cue_text})

    if isinstance(m, ModelClarify):
        sid = step_id_for(m.entry_id) if m.entry_id else None
        step = next((s for s in state.steps if s.id == sid), None)
        if m.entry_id and step is None:
            return rej("unknown_target", m.entry_id)
        text = (f"Kaun sa {step.ingredient}? Ek baar phir bata dijiye." if step and step.ingredient
                else "Ek baar phir bata dijiye?")
        return Proposal.model_validate({**base, "op": "clarify", "target_step_id": sid,
                                        "clarify_text": text, "note": m.reason[:200]})

    return Proposal.model_validate({**base, "op": "no_change", "note": m.reason[:200]})
