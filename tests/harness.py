"""Text-mode driver shared by the fixture tests: rules -> reducer -> cue policy.

It mirrors what server/pipeline.py does for one final utterance, without audio, the agent or
the store. Fixture expectations are checked by tests, never by application code.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from server import cuepolicy, lexicon, reducer, rules
from server.contracts import (
    ApplyResult,
    Proposal,
    Question,
    Rejection,
    SessionState,
    Step,
    Utterance,
)

FIXTURES = Path(__file__).resolve().parent.parent / "fixtures"


def load(name: str) -> dict[str, Any]:
    data: dict[str, Any] = json.loads((FIXTURES / name).read_text(encoding="utf-8"))
    return data


class Driver:
    def __init__(self, state: SessionState) -> None:
        self.state = state
        self.fragment: Utterance | None = None
        self.seq = 0
        self.last_op: str | None = None
        self.rejections: list[Rejection] = []
        self.revisions: list[Any] = []

    def say(self, text: str, t_ms: int = 0, source: str = "cook", uid: str | None = None) -> None:
        self.seq += 1
        utt = Utterance(id=uid or f"u{self.seq}", session_id=self.state.session_id, seq=self.seq,
                        text=text, start_ms=t_ms, end_ms=t_ms + 1500, source=source,
                        origin="typed", segment_key=f"k{self.seq}")
        if source == "assistant":
            q = cuepolicy.due(self.state, t_ms, t_ms - 10_000)
            if q is not None:
                self._replace_question(q)
            self.last_op = None
            return
        for part in rules.statements(self.state, utt):
            self._one(part)

    def _replace_question(self, q: Question) -> None:
        self.state = self.state.model_copy(deep=True)
        self.state.questions = [q if x.id == q.id else x for x in self.state.questions]

    def _one(self, utt: Utterance) -> None:
        frag_ids: list[str] = []
        if self.fragment is not None:
            frag_ids = [self.fragment.id]
            utt = rules.join(self.fragment, utt)
            self.fragment = None
        p: Proposal | None = rules.propose(self.state, utt, frag_ids)
        if p is None:
            self.last_op = None
            return
        if p.op == "no_change" and p.note == "fragment":
            self.fragment = utt
            self.last_op = "no_change"
            return
        self.last_op = p.op
        res = reducer.apply(self.state, utt, p)
        if isinstance(res, Rejection):
            self.rejections.append(res)
            return
        assert isinstance(res, ApplyResult)
        self.state = res.state
        self.revisions.extend(res.revisions)
        q = cuepolicy.maybe_open(self.state, p, utt.end_ms)
        if q is not None:
            self.state = self.state.model_copy(deep=True)
            self.state.questions.append(q)


def _contains(text: str, words: str) -> bool:
    """Substring match, or the same canonical tokens in order (Devanagari or Latin)."""
    if words.casefold() in text.casefold():
        return True
    have, want = lexicon.tokens(text), lexicon.tokens(words)
    return any(have[i:i + len(want)] == want for i in range(len(have)))


def state_from(given: dict[str, Any]) -> SessionState:
    steps = [Step(**s) for s in given.get("steps", [])]
    qs = [Question(**q) for q in given.get("questions", [])]
    return SessionState(session_id="t", dish=given.get("dish"), steps=steps, questions=qs,
                        revision=given.get("revision", 0))


def check(drv: Driver, before: SessionState, exp: dict[str, Any], label: str) -> list[str]:
    st, errs = drv.state, []
    live = [q for q in st.questions if q.status in ("open", "asked")]
    if "op" in exp and drv.last_op != exp["op"]:
        errs.append(f"op {drv.last_op} != {exp['op']}")
    if "dish" in exp and st.dish != exp["dish"]:
        errs.append(f"dish {st.dish!r}")
    if exp.get("unchanged") and st.model_dump() != before.model_dump():
        errs.append("state changed")
    if exp.get("steps_unchanged") and [s.model_dump() for s in st.steps] != \
            [s.model_dump() for s in before.steps]:
        errs.append("steps changed")
    if "steps" in exp:
        if len(st.steps) != len(exp["steps"]):
            errs.append(f"{len(st.steps)} steps != {len(exp['steps'])}: "
                        f"{[(s.ingredient, s.qty, s.phase) for s in st.steps]}")
        for s, e in zip(st.steps, exp["steps"], strict=False):
            got = s.model_dump()
            for k, v in e.items():
                if k == "cue_contains":
                    if not _contains(s.cue_text or "", v):
                        errs.append(f"{s.id} cue {s.cue_text!r}")
                elif k == "cue_utterance":
                    if s.cue_utterance_id != v:
                        errs.append(f"{s.id} cue utterance {s.cue_utterance_id}")
                elif got.get(k) != v:
                    errs.append(f"{s.id}.{k} {got.get(k)!r} != {v!r}")
    if "corrections" in exp:
        counts: dict[str, int] = {}
        for r in drv.revisions:
            if r.op == "correct" and r.field == "qty" and r.step_id:
                counts[r.step_id] = counts.get(r.step_id, 0) + 1
        if counts != exp["corrections"]:
            errs.append(f"corrections {counts}")
    if "open_questions" in exp and len(live) != exp["open_questions"]:
        errs.append(f"{len(live)} live questions")
    if "question" in exp:
        q = live[-1] if live else None
        if q is None:
            errs.append("no live question")
        else:
            for k, v in exp["question"].items():
                if getattr(q, k) != v:
                    errs.append(f"question.{k} {getattr(q, k)!r} != {v!r}")
    if "clarify_contains" in exp:
        texts = " | ".join(q.text for q in live if q.kind == "clarify")
        if exp["clarify_contains"].casefold() not in texts.casefold():
            errs.append(f"clarify text {texts!r}")
    return [f"{label}: {e}" for e in errs]
