"""SQLite persistence for Miraaz sessions.

One Store per process. Every statement runs under a lock; commit() is a single
compare-and-swap transaction. The revisions table is insert-only. No utterance
text is ever logged.
"""

from __future__ import annotations

import json
import sqlite3
import threading
from collections.abc import Sequence
from datetime import UTC, datetime
from pathlib import Path

from server.contracts import (
    ApplyResult,
    Question,
    Revision,
    SessionState,
    SessionSummary,
    Step,
    Utterance,
)

_SCHEMA = """
CREATE TABLE IF NOT EXISTS sessions (
    session_id TEXT PRIMARY KEY,
    dish TEXT,
    revision INTEGER NOT NULL DEFAULT 0,
    clips_allowed INTEGER NOT NULL DEFAULT 0,
    pending_utterance_ids TEXT NOT NULL DEFAULT '[]',
    started_at TEXT NOT NULL,
    stopped_at TEXT
);
CREATE TABLE IF NOT EXISTS utterances (
    id TEXT PRIMARY KEY,
    session_id TEXT NOT NULL,
    seq INTEGER NOT NULL,
    text TEXT NOT NULL,
    start_ms INTEGER NOT NULL,
    end_ms INTEGER NOT NULL,
    source TEXT NOT NULL,
    origin TEXT NOT NULL,
    lang TEXT,
    clip_path TEXT,
    segment_key TEXT NOT NULL,
    UNIQUE (session_id, segment_key)
);
CREATE TABLE IF NOT EXISTS steps (
    session_id TEXT NOT NULL,
    id TEXT NOT NULL,
    ord INTEGER NOT NULL,
    kind TEXT NOT NULL,
    action TEXT NOT NULL,
    ingredient TEXT,
    qty REAL,
    qty_max REAL,
    unit TEXT,
    amount_text TEXT,
    phase TEXT NOT NULL,
    cue_text TEXT,
    cue_utterance_id TEXT,
    evidence_ids TEXT NOT NULL DEFAULT '[]',
    position INTEGER NOT NULL,
    PRIMARY KEY (session_id, id)
);
CREATE TABLE IF NOT EXISTS revisions (
    row_id INTEGER PRIMARY KEY AUTOINCREMENT,
    session_id TEXT NOT NULL,
    rev INTEGER NOT NULL,
    op TEXT NOT NULL,
    step_id TEXT,
    field TEXT,
    old_value TEXT,
    new_value TEXT,
    utterance_id TEXT NOT NULL,
    decided_by TEXT NOT NULL,
    proposal_json TEXT
);
CREATE INDEX IF NOT EXISTS idx_revisions_session ON revisions (session_id, row_id);
CREATE TABLE IF NOT EXISTS questions (
    session_id TEXT NOT NULL,
    id TEXT NOT NULL,
    kind TEXT NOT NULL,
    target_step_id TEXT,
    text TEXT NOT NULL,
    options TEXT NOT NULL DEFAULT '[]',
    pending_proposal_json TEXT,
    status TEXT NOT NULL,
    opened_at_ms INTEGER NOT NULL,
    asked_at_ms INTEGER,
    answer_utterance_id TEXT,
    position INTEGER NOT NULL,
    PRIMARY KEY (session_id, id)
);
"""

_UTT_COLS = (
    "id, session_id, seq, text, start_ms, end_ms, source, origin, lang, clip_path, segment_key"
)


def _now_iso() -> str:
    return datetime.now(UTC).isoformat(timespec="seconds")


def _dump_value(value: str | float | None) -> str | None:
    return None if value is None else json.dumps(value)


def _load_value(raw: str | None) -> str | float | None:
    if raw is None:
        return None
    value: str | float | None = json.loads(raw)
    return value


class Store:
    def __init__(self, path: str | Path) -> None:
        self._path = str(path)
        self._lock = threading.RLock()
        self._conn = sqlite3.connect(self._path, check_same_thread=False, isolation_level=None)
        self._conn.row_factory = sqlite3.Row
        with self._lock:
            if self._path != ":memory:":
                self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=NORMAL")
            self._conn.executescript(_SCHEMA)

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    # ---- sessions -------------------------------------------------------

    def create_session(self, session_id: str, clips_allowed: bool) -> SessionState:
        with self._lock:
            self._conn.execute(
                "INSERT INTO sessions (session_id, clips_allowed, started_at) VALUES (?, ?, ?)",
                (session_id, int(clips_allowed), _now_iso()),
            )
        return SessionState(session_id=session_id, clips_allowed=clips_allowed)

    def stop_session(self, session_id: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE sessions SET stopped_at = ? WHERE session_id = ? AND stopped_at IS NULL",
                (_now_iso(), session_id),
            )

    def list_sessions(self) -> list[SessionSummary]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT s.session_id, s.dish, s.started_at, s.stopped_at,"
                " (SELECT COUNT(*) FROM steps t WHERE t.session_id = s.session_id) AS n"
                " FROM sessions s ORDER BY s.started_at DESC, s.rowid DESC"
            ).fetchall()
        return [
            SessionSummary(
                session_id=r["session_id"],
                dish=r["dish"],
                started_at=r["started_at"],
                stopped_at=r["stopped_at"],
                steps=r["n"],
            )
            for r in rows
        ]

    # ---- utterances -----------------------------------------------------

    def add_utterance(self, utt: Utterance) -> bool:
        with self._lock:
            cur = self._conn.execute(
                f"INSERT OR IGNORE INTO utterances ({_UTT_COLS}) VALUES (?,?,?,?,?,?,?,?,?,?,?)",  # noqa: S608
                (
                    utt.id,
                    utt.session_id,
                    utt.seq,
                    utt.text,
                    utt.start_ms,
                    utt.end_ms,
                    utt.source,
                    utt.origin,
                    utt.lang,
                    utt.clip_path,
                    utt.segment_key,
                ),
            )
            return cur.rowcount == 1

    def set_clip(self, utterance_id: str, clip_path: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE utterances SET clip_path = ? WHERE id = ?", (clip_path, utterance_id)
            )

    def get_utterance(self, utterance_id: str) -> Utterance | None:
        with self._lock:
            row = self._conn.execute(
                f"SELECT {_UTT_COLS} FROM utterances WHERE id = ?",  # noqa: S608
                (utterance_id,),
            ).fetchone()
        if row is None:
            return None
        return Utterance(**{k: row[k] for k in row.keys()})  # noqa: SIM118

    # ---- state ----------------------------------------------------------

    def commit(self, session_id: str, expected_revision: int, result: ApplyResult) -> bool:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                cur = self._conn.execute(
                    "SELECT revision FROM sessions WHERE session_id = ?", (session_id,)
                ).fetchone()
                if cur is None or cur["revision"] != expected_revision:
                    self._conn.execute("ROLLBACK")
                    return False
                self._write_state(result.state)
                self._conn.executemany(
                    "INSERT INTO revisions (session_id, rev, op, step_id, field, old_value,"
                    " new_value, utterance_id, decided_by, proposal_json)"
                    " VALUES (?,?,?,?,?,?,?,?,?,?)",
                    [
                        (
                            session_id,
                            r.rev,
                            r.op,
                            r.step_id,
                            r.field,
                            _dump_value(r.old_value),
                            _dump_value(r.new_value),
                            r.utterance_id,
                            r.decided_by,
                            r.proposal_json,
                        )
                        for r in result.revisions
                    ],
                )
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise
            return True

    def save_state(self, state: SessionState) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self._write_state(state)
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise

    def _write_state(self, state: SessionState) -> None:
        """Replace the session row's mutable fields, steps and questions. Caller holds the lock."""
        sid = state.session_id
        self._conn.execute(
            "UPDATE sessions SET dish = ?, revision = ?, clips_allowed = ?,"
            " pending_utterance_ids = ?,"
            " stopped_at = CASE WHEN ? = 1 THEN COALESCE(stopped_at, ?) ELSE stopped_at END"
            " WHERE session_id = ?",
            (
                state.dish,
                state.revision,
                int(state.clips_allowed),
                json.dumps(state.pending_utterance_ids),
                int(state.stopped),
                _now_iso(),
                sid,
            ),
        )
        self._conn.execute("DELETE FROM steps WHERE session_id = ?", (sid,))
        self._conn.execute("DELETE FROM questions WHERE session_id = ?", (sid,))
        self._conn.executemany(
            "INSERT INTO steps (session_id, id, ord, kind, action, ingredient, qty, qty_max,"
            " unit, amount_text, phase, cue_text, cue_utterance_id, evidence_ids, position)"
            " VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    sid,
                    s.id,
                    s.ord,
                    s.kind,
                    s.action,
                    s.ingredient,
                    s.qty,
                    s.qty_max,
                    s.unit,
                    s.amount_text,
                    s.phase,
                    s.cue_text,
                    s.cue_utterance_id,
                    json.dumps(s.evidence_ids),
                    i,
                )
                for i, s in enumerate(state.steps)
            ],
        )
        self._conn.executemany(
            "INSERT INTO questions (session_id, id, kind, target_step_id, text, options,"
            " pending_proposal_json, status, opened_at_ms, asked_at_ms, answer_utterance_id,"
            " position) VALUES (?,?,?,?,?,?,?,?,?,?,?,?)",
            [
                (
                    sid,
                    q.id,
                    q.kind,
                    q.target_step_id,
                    q.text,
                    json.dumps(q.options),
                    q.pending_proposal_json,
                    q.status,
                    q.opened_at_ms,
                    q.asked_at_ms,
                    q.answer_utterance_id,
                    i,
                )
                for i, q in enumerate(state.questions)
            ],
        )

    def load_state(self, session_id: str) -> SessionState:
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM sessions WHERE session_id = ?", (session_id,)
            ).fetchone()
            if row is None:
                raise KeyError(session_id)
            step_rows = self._conn.execute(
                "SELECT * FROM steps WHERE session_id = ? ORDER BY position", (session_id,)
            ).fetchall()
            q_rows = self._conn.execute(
                "SELECT * FROM questions WHERE session_id = ? ORDER BY position", (session_id,)
            ).fetchall()
        steps = [
            Step(
                id=r["id"],
                ord=r["ord"],
                kind=r["kind"],
                action=r["action"],
                ingredient=r["ingredient"],
                qty=r["qty"],
                qty_max=r["qty_max"],
                unit=r["unit"],
                amount_text=r["amount_text"],
                phase=r["phase"],
                cue_text=r["cue_text"],
                cue_utterance_id=r["cue_utterance_id"],
                evidence_ids=json.loads(r["evidence_ids"]),
            )
            for r in step_rows
        ]
        questions = [
            Question(
                id=r["id"],
                kind=r["kind"],
                target_step_id=r["target_step_id"],
                text=r["text"],
                options=json.loads(r["options"]),
                pending_proposal_json=r["pending_proposal_json"],
                status=r["status"],
                opened_at_ms=r["opened_at_ms"],
                asked_at_ms=r["asked_at_ms"],
                answer_utterance_id=r["answer_utterance_id"],
            )
            for r in q_rows
        ]
        return SessionState(
            session_id=session_id,
            dish=row["dish"],
            revision=row["revision"],
            clips_allowed=bool(row["clips_allowed"]),
            steps=steps,
            questions=questions,
            pending_utterance_ids=json.loads(row["pending_utterance_ids"]),
            stopped=row["stopped_at"] is not None,
        )

    def history(self, session_id: str, step_id: str | None = None) -> list[Revision]:
        sql = (
            "SELECT rev, op, step_id, field, old_value, new_value, utterance_id, decided_by,"
            " proposal_json FROM revisions WHERE session_id = ?"
        )
        params: Sequence[str] = (session_id,)
        if step_id is not None:
            sql += " AND step_id = ?"
            params = (session_id, step_id)
        sql += " ORDER BY row_id"
        with self._lock:
            rows = self._conn.execute(sql, params).fetchall()
        return [
            Revision(
                rev=r["rev"],
                op=r["op"],
                step_id=r["step_id"],
                field=r["field"],
                old_value=_load_value(r["old_value"]),
                new_value=_load_value(r["new_value"]),
                utterance_id=r["utterance_id"],
                decided_by=r["decided_by"],
                proposal_json=r["proposal_json"],
            )
            for r in rows
        ]
