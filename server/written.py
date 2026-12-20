"""A cook's own written instructions. Every submission is a separate review draft."""
from __future__ import annotations

import uuid
from typing import Annotated

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field, StringConstraints, model_validator

from server import reducer
from server.contracts import ApplyResult, Proposal, Rejection, SessionState, Utterance
from server.store import Store

Short = Annotated[str, StringConstraints(strip_whitespace=True, max_length=100)]
Line = Annotated[str, StringConstraints(strip_whitespace=True, max_length=1000)]


class WrittenStep(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ingredient: Short = ""
    amount: Short = ""
    method: Line = Field(min_length=1)
    cue: Line = ""

    @model_validator(mode="after")
    def check_amount(self) -> WrittenStep:
        if self.amount and not self.ingredient:
            raise ValueError("Enter an ingredient for this amount")
        return self


class WrittenRecipe(BaseModel):
    model_config = ConfigDict(extra="forbid")
    title: Short = Field(min_length=1)
    steps: list[WrittenStep] = Field(min_length=1, max_length=100)
    incomplete: bool = Field(strict=True)


class Draft(BaseModel):
    session_id: str


def build_draft(sid: str, recipe: WrittenRecipe) -> tuple[ApplyResult, list[Utterance]]:
    # Preserve free text verbatim, even when it looks like a vocabulary key.
    state = SessionState(session_id=sid)
    evidence = []
    revisions = []
    for i, step in enumerate([None, *recipe.steps]):
        text = recipe.title if step is None else "\n".join(filter(None, (
            step.ingredient, step.amount, step.cue, step.method)))
        utt = Utterance(id=f"{sid}-u{i}", session_id=sid, seq=i, origin="typed", text=text,
                        start_ms=0, end_ms=0, segment_key=f"written-{i}")
        proposal = Proposal(
            op="add", utterance_id=utt.id, base_revision=state.revision, evidence_span=text,
            dish=recipe.title if step is None else None,
            action=step.method if step else None, phase="instruction",
            ingredient=(step.ingredient or None) if step else None,
            amount_text=(step.amount or None) if step else None,
            cue_text=(step.cue or None) if step else None,
        )
        result = reducer.apply(state, utt, proposal)
        if isinstance(result, Rejection):
            raise ValueError("Invalid written step")
        state = result.state
        evidence.append(utt)
        revisions.extend(result.revisions)
    state.stopped = True
    return ApplyResult(state=state, revisions=revisions), evidence


def routes(store: Store) -> APIRouter:
    router = APIRouter()

    @router.post("/api/written", status_code=201)
    def create(recipe: WrittenRecipe) -> Draft:
        sid = uuid.uuid4().hex
        result, evidence = build_draft(sid, recipe)
        store.create_written(result, evidence, recipe.incomplete)
        return Draft(session_id=sid)

    return router
