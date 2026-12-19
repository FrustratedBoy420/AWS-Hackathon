"""In-memory Pipeline for UI work only. Not the real pipeline: it decides nothing."""

from __future__ import annotations

from datetime import UTC, datetime

from server.contracts import (
    Delta,
    Revision,
    SessionState,
    SessionSummary,
    Step,
    Utterance,
)

_FAKE_TRACE: dict[str, object] = {"decided_by": "fake"}


class FakePipeline:
    def __init__(self) -> None:
        self._states: dict[str, SessionState] = {}
        self._history: dict[str, list[Revision]] = {}
        self._started: dict[str, str] = {}
        self._stopped: dict[str, str] = {}

    async def start(self, session_id: str, clips_allowed: bool) -> SessionState:
        state = SessionState(session_id=session_id, clips_allowed=clips_allowed)
        self._states[session_id] = state
        self._history[session_id] = []
        self._started[session_id] = datetime.now(UTC).isoformat(timespec="seconds")
        return state.model_copy(deep=True)

    async def handle_final(self, utterance: Utterance) -> list[Delta]:
        state = self._states.get(utterance.session_id)
        if state is None or state.stopped:
            return [
                Delta(type="error", session_id=utterance.session_id, reason="session_stopped")
            ]
        n = len(state.steps) + 1
        state.steps.append(
            Step(
                id=f"s{n}",
                ord=n,
                kind="add",
                phase="completed",
                action=utterance.text,
                evidence_ids=[utterance.id],
            )
        )
        state.revision += 1
        rev = Revision(
            rev=state.revision,
            op="add",
            step_id=f"s{n}",
            field="step",
            new_value=utterance.text,
            utterance_id=utterance.id,
            decided_by="rules",
        )
        self._history[utterance.session_id].append(rev)
        return [
            Delta(type="utterance", session_id=state.session_id, utterance=utterance),
            Delta(
                type="state",
                session_id=state.session_id,
                state=state.model_copy(deep=True),
                revisions=[rev],
                trace=dict(_FAKE_TRACE),
            ),
        ]

    async def tick(
        self, session_id: str, now_ms: int, last_speech_end_ms: int
    ) -> list[Delta]:
        return []

    async def confirm(self, session_id: str, question_id: str, accept: bool) -> list[Delta]:
        return []

    async def stop(self, session_id: str) -> SessionState:
        state = self._states[session_id]
        state.stopped = True
        self._stopped[session_id] = datetime.now(UTC).isoformat(timespec="seconds")
        return state.model_copy(deep=True)

    def load(self, session_id: str) -> tuple[SessionState, list[Revision]]:
        if session_id not in self._states:
            raise KeyError(session_id)
        return self._states[session_id].model_copy(deep=True), list(self._history[session_id])

    def list_sessions(self) -> list[SessionSummary]:
        return [
            SessionSummary(
                session_id=sid,
                dish=s.dish,
                started_at=self._started[sid],
                stopped_at=self._stopped.get(sid),
                steps=len(s.steps),
            )
            for sid, s in self._states.items()
        ]
