"""The real Pipeline: store + agent (optional) + rules guard + reducer + cue policy.

One asyncio lock per session makes this the single writer for that session. The agent runs in a
thread so capture never waits (hard rule 2). With an agent, every final cook statement gets one
agent turn and the rules act as an independent guard; if they disagree, nothing is written and
the utterance is marked pending (D-017). Without an agent, the rules decide and every revision
and trace says decided_by "rules" (honest labels, hard rule 6).
"""

from __future__ import annotations

import asyncio
import logging
import time
from collections.abc import Callable

from server import adapter, agent_context, cuepolicy, reducer, rules
from server.contracts import (
    ApplyResult,
    Delta,
    Proposal,
    Question,
    Rejection,
    Revision,
    SessionState,
    SessionSummary,
    Utterance,
)
from server.store import Store

log = logging.getLogger("miraaz.pipeline")

# The agent gets the current state and one statement and returns raw JSON in the owner schema.
# server/agent.py (T09) provides it; tests pass a stub.
AgentFn = Callable[[SessionState, Utterance], str]


def _conflict(agent: Proposal, guard: Proposal | None) -> str | None:
    """Identify the first disagreement without logging either proposal or the cook's words."""
    if guard is None:
        return None if agent.op in ("no_change", "clarify") else "missing_guard"
    if agent.op != guard.op:
        return "op"
    if agent.op in ("correct", "add"):
        if agent.qty is None and agent.amount_text != guard.amount_text:
            return "amount_text"
        for field in ("qty", "qty_max", "unit"):
            if getattr(agent, field) != getattr(guard, field):
                return field
    if agent.op == "correct" and agent.target_step_id != guard.target_step_id:
        return "target_step_id"
    if agent.op == "add":
        for field in ("ingredient", "phase", "step_kind", "action", "cue_text"):
            if getattr(agent, field) != getattr(guard, field):
                return field
    if agent.op == "answer":
        if guard.note == "skip":
            return "skip"
        if agent.question_id != guard.question_id:
            return "question_id"
    return None


def _brief(p: Proposal | None) -> dict[str, object] | None:
    if p is None:
        return None
    return p.model_dump(include={"op", "target_step_id", "ingredient", "qty", "qty_max", "unit",
                                 "phase", "question_id", "decided_by", "note"}, exclude_none=True)


class _Session:
    def __init__(self, state: SessionState) -> None:
        self.state = state
        self.lock = asyncio.Lock()
        self.fragment: Utterance | None = None
        self.queued = 0


class RealPipeline:
    def __init__(self, store: Store, agent: AgentFn | None = None) -> None:
        self.store = store
        self.agent = agent
        self._sessions: dict[str, _Session] = {}

    # ---- lifecycle ------------------------------------------------------

    async def start(self, session_id: str, clips_allowed: bool) -> SessionState:
        state = self.store.create_session(session_id, clips_allowed)
        self._sessions[session_id] = _Session(state)
        log.info("session start id=%s clips=%s agent=%s", session_id, clips_allowed,
                 self.agent is not None)
        return state.model_copy(deep=True)

    def title(self, sid: str, dish: str) -> SessionState:
        session = self._get(sid)
        session.state.dish = dish
        self.store.save_state(session.state)
        return session.state.model_copy(deep=True)

    async def stop(self, session_id: str) -> SessionState:
        s = self._get(session_id)
        async with s.lock:
            st = s.state.model_copy(deep=True)
            expired = {q.id: q for q in cuepolicy.expire_all(st)}
            st.questions = [expired.get(q.id, q) for q in st.questions]
            st.stopped = True
            st.pending_utterance_ids = st.pending_utterance_ids + (
                [s.fragment.id] if s.fragment else [])
            s.fragment = None
            self.store.save_state(st)
            self.store.stop_session(session_id)
            s.state = st
            return st.model_copy(deep=True)

    def load(self, session_id: str) -> tuple[SessionState, list[Revision]]:
        return self.store.load_state(session_id), self.store.history(session_id)

    def list_sessions(self) -> list[SessionSummary]:
        return self.store.list_sessions()

    def _get(self, session_id: str) -> _Session:
        s = self._sessions.get(session_id)
        if s is None:
            s = _Session(self.store.load_state(session_id))
            self._sessions[session_id] = s
        return s

    # ---- utterances -----------------------------------------------------

    async def handle_final(self, utterance: Utterance, *,
                           timing: dict[str, int] | None = None,
                           voice_end: float | None = None) -> list[Delta]:
        s = self._get(utterance.session_id)
        s.queued += 1
        try:
            async with s.lock:
                return await self._handle(s, utterance, timing, voice_end)
        finally:
            s.queued -= 1

    async def _handle(self, s: _Session, utt: Utterance, timing: dict[str, int] | None,
                      voice_end: float | None) -> list[Delta]:
        sid = utt.session_id
        if s.state.stopped:
            return [Delta(type="rejected", session_id=sid, reason="session_stopped")]
        if not s.state.clips_allowed and utt.clip_path:
            utt = utt.model_copy(update={"clip_path": None})
        if not await asyncio.to_thread(self.store.add_utterance, utt):
            log.info("duplicate utterance id=%s", utt.id)
            existing = self.store.get_utterance(utt.id)
            same = existing == utt
            return [Delta(type="rejected", session_id=sid,
                          reason="duplicate" if same else "evidence_conflict",
                          state=s.state.model_copy(deep=True) if same else None)]
        out = [Delta(type="utterance", session_id=sid, utterance=utt)]
        if utt.source == "assistant":
            return out
        for part in rules.statements(s.state, utt):
            if part.id != utt.id:
                self.store.add_utterance(part)
            results = await self._statement(s, part)
            for delta in results:
                if delta.trace is not None:
                    if timing is not None:
                        delta.trace.update(timing)
                    if voice_end is not None:
                        elapsed = round((time.monotonic() - voice_end) * 1000)
                        delta.trace["speech_to_commit_ms"] = elapsed
                    await asyncio.to_thread(self.store.attempt, sid, part.id, delta.type,
                                            delta.trace)
            out += results
        return out

    async def _statement(self, s: _Session, utt: Utterance) -> list[Delta]:
        sid = utt.session_id
        frag_ids: list[str] = []
        if s.fragment is not None:
            frag_ids = [s.fragment.id]
            utt = rules.join(s.fragment, utt)
            s.fragment = None
        guard = rules.propose(s.state, utt, frag_ids)
        if guard is not None and guard.op == "no_change" and guard.note == "fragment":
            s.fragment = utt
            return [Delta(type="pending", session_id=sid, reason="fragment",
                          trace={"utterance_id": utt.id, "rules": _brief(guard)})]

        trace: dict[str, object] = {"utterance_id": utt.id, "rules": _brief(guard)}
        chosen: Proposal | None
        if self.agent is None:
            chosen = guard
            trace["mode"] = "rules fallback"
        else:
            trace["mode"] = "agent with rules guard"
            context = agent_context.bounded(s.state, utt)
            trace["allowed_entries"] = [e["entry_id"] for e in agent_context.entries(context)]
            trace["allowed_questions"] = [
                q["question_id"] for q in agent_context.open_questions(context)]
            trace["base_revision"] = s.state.revision
            trace["input"] = agent_context.user_message(context, utt)
            t0 = time.monotonic()
            try:
                raw = await asyncio.to_thread(self.agent, context, utt)
            except Exception as exc:  # noqa: BLE001 - fail closed on any agent failure
                log.warning("agent error id=%s err=%s", utt.id, type(exc).__name__)
                raw = ""
            trace["agent_ms"] = round((time.monotonic() - t0) * 1000)
            trace["agent_raw"] = raw[:4096]
            trace["sdk_attempts"] = getattr(self.agent, "attempts", None)
            parsed = adapter.from_model(raw, context, utt)
            if isinstance(parsed, Rejection):
                trace["validation"] = parsed.model_dump()
                return self._pending(s, utt, parsed.reason, trace)
            parsed = parsed.model_copy(update={"evidence_ids": frag_ids})
            trace["agent"] = _brief(parsed)
            # The owner schema cannot represent a dish title. Keep metadata rule-labelled
            # only when the agent agrees that there is no cooking step.
            if guard and guard.dish and parsed.op == "no_change":
                chosen = guard
            elif guard and guard.op == parsed.op == "clarify":
                # Only code can bind a choice to a pending amount or a step.
                chosen = guard
            elif guard and guard.note == "skip" and parsed.op == "no_change":
                chosen = guard
            elif conflict := _conflict(parsed, guard):
                trace["conflict_field"] = conflict
                trace["validation"] = "guard_disagreement"
                return self._pending(s, utt, "guard_disagreement", trace)
            else:
                chosen = parsed
                if guard and parsed.op == "answer":
                    # Keep the complete spoken cue, never a model-selected fragment.
                    chosen = parsed.model_copy(update={"cue_text": guard.cue_text,
                                                       "note": guard.note})

        if chosen is None:
            return self._pending(s, utt, "unread", trace)
        if chosen.note == "candidate" and chosen.op == "answer":
            st = s.state.model_copy(deep=True)
            question = next(q for q in st.questions if q.id == chosen.question_id)
            question.pending_proposal_json = chosen.model_dump_json()
            question.text = f"“{utt.text}” — Attach this cue to the step?"
            self.store.save_state(st)
            s.state = st
            trace["validation"] = "awaiting confirmation"
            return [Delta(type="question", session_id=sid, state=st,
                          question=question, trace=trace)]
        started = time.monotonic()
        res = reducer.apply(s.state, utt, chosen)
        if isinstance(res, Rejection):
            trace["validation"] = res.model_dump()
            return self._pending(s, utt, res.reason, trace)
        trace["validation"] = "accepted"
        trace["decided_by"] = chosen.decided_by
        # Cancellation cannot interrupt SQLite in its worker thread. Keep the session lock
        # until that worker finishes, or a disconnect could save an older card over its result.
        commit = asyncio.create_task(asyncio.to_thread(self._commit, s, utt, chosen, res, trace))
        try:
            result = await asyncio.shield(commit)
        except asyncio.CancelledError:
            await commit
            raise
        if result[0].trace is not None:
            result[0].trace["apply_ms"] = round((time.monotonic() - started) * 1000)
            result[0].trace["revision"] = s.state.revision
        return result

    def _commit(self, s: _Session, utt: Utterance, p: Proposal, res: ApplyResult,
                trace: dict[str, object]) -> list[Delta]:
        sid = utt.session_id
        state = res.state
        opened = res.opened_question
        if (not state.stopped and not any(x.kind == "cue" for x in state.questions)
                and (q := cuepolicy.maybe_open(state, p, utt.end_ms))):
            state = state.model_copy(deep=True)
            state.questions.append(q)
            opened = q
        result = ApplyResult(state=state, revisions=res.revisions, opened_question=opened)
        if res.revisions:
            if not self.store.commit(sid, s.state.revision, result):
                s.state = self.store.load_state(sid)
                trace["validation"] = "stale_revision"
                return self._pending(s, utt, "stale_revision", trace)
        else:
            self.store.save_state(state)
        s.state = state
        log.info("commit id=%s op=%s rev=%s by=%s", utt.id, p.op, state.revision, p.decided_by)
        out = [Delta(type="state", session_id=sid, state=state.model_copy(deep=True),
                     revisions=res.revisions, trace=trace)]
        if p.op == "no_change":
            out[0].reason = p.note
        return out

    def _pending(self, s: _Session, utt: Utterance, reason: str,
                 trace: dict[str, object]) -> list[Delta]:
        st = s.state.model_copy(deep=True)
        base_id = utt.id
        if base_id not in st.pending_utterance_ids:
            st.pending_utterance_ids.append(base_id)
        self.store.save_state(st)
        s.state = st
        log.info("pending id=%s reason=%s", utt.id, reason)
        return [Delta(type="pending", session_id=utt.session_id, reason=reason,
                      state=st.model_copy(deep=True), trace=trace)]

    # ---- questions ------------------------------------------------------

    async def tick(self, session_id: str, now_ms: int, last_speech_end_ms: int) -> list[Delta]:
        s = self._get(session_id)
        if s.state.stopped or s.lock.locked():
            return []
        async with s.lock:
            changed: list[Question] = cuepolicy.expire_stale(s.state, now_ms)
            asked = cuepolicy.due(s.state, now_ms, last_speech_end_ms, queued_finals=s.queued)
            if asked is not None and not any(q.asked_at_ms is not None for q in s.state.questions):
                changed.append(asked)
            if not changed:
                return []
            st = s.state.model_copy(deep=True)
            by_id = {q.id: q for q in changed}
            st.questions = [by_id.get(q.id, q) for q in st.questions]
            self.store.save_state(st)
            s.state = st
            out = [Delta(type="question", session_id=session_id, question=q,
                         state=st.model_copy(deep=True)) for q in changed]
            return out

    async def confirm(self, session_id: str, question_id: str, accept: bool) -> list[Delta]:
        return await self.choose(session_id, question_id, "confirm" if accept else "skip", None)

    async def choose(self, session_id: str, question_id: str, choice: str,
                     revision: int | None, *, review: bool = False) -> list[Delta]:
        s = self._get(session_id)

        def reject(reason: str) -> list[Delta]:
            return [Delta(type="rejected", session_id=session_id, reason=reason,
                          state=s.state.model_copy(deep=True))]

        async with s.lock:
            if revision is not None and revision != s.state.revision:
                return reject("stale_revision")
            q = next((x for x in s.state.questions if x.id == question_id), None)
            if not q or s.state.stopped != review:
                return reject("unknown_question")
            if review:
                if (q.status != "expired" or not q.pending_proposal_json
                        or self.store.details(session_id)["saved_at"]):
                    return reject("question_closed")
            elif q.status not in ("open", "asked"):
                return reject("unknown_question")
            if choice == "skip" or (choice in ("dahi", "wahi") and choice in q.options):
                st = s.state.model_copy(deep=True)
                for x in st.questions:
                    if x.id == question_id:
                        x.status = "skipped"
                self.store.save_state(st)
                s.state = st
                return [Delta(type="state", session_id=session_id, state=st, reason="skipped")]
            if not q.pending_proposal_json:
                return reject("no_candidate")
            pend = Proposal.model_validate_json(q.pending_proposal_json)
            utt = self.store.get_utterance(pend.utterance_id)
            if not utt or utt.session_id != session_id:
                return reject("missing_evidence")
            if q.kind == "cue" and pend.note == "candidate" and choice == "confirm":
                op, target = "answer", q.target_step_id
            elif pend.note == "repeat" and choice in ("phir se", "confirm"):
                op, target = "add", None
            elif choice in q.options and choice.startswith("s"):
                op, target = "correct", choice
            elif choice == "dhai" and choice in q.options and pend.target_step_id:
                op, target = "correct", pend.target_step_id
            else:
                return reject("invalid_choice")
            if op == "correct" and any(
                r.step_id == target and r.rev > pend.base_revision
                for r in self.store.history(session_id)
            ):
                return reject("stale_revision")
            p = pend.model_copy(update={"op": op, "target_step_id": target,
                                        "base_revision": s.state.revision, "question_id": q.id,
                                        "clarify_text": None, "note": "confirmed"})
            res = reducer.apply(s.state, utt, p, review=review)
            if isinstance(res, Rejection):
                return reject(res.reason)
            trace: dict[str, object] = {"utterance_id": utt.id, "mode": "explicit confirm",
                                        "choice": choice, "validation": "accepted"}
            result = self._commit(s, utt, p, res, trace)
            trace["revision"] = s.state.revision
            self.store.attempt(session_id, utt.id, result[0].type, trace)
            return result

    def forget(self, sid: str) -> None:
        self._sessions.pop(sid, None)
