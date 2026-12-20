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
CREATE TABLE IF NOT EXISTS changes (
    sequence INTEGER PRIMARY KEY, session_id TEXT NOT NULL
        REFERENCES sessions(session_id) ON DELETE CASCADE,
    rev INTEGER NOT NULL, patch TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_changes_session ON changes(session_id, sequence);
CREATE TABLE IF NOT EXISTS lifecycle (
    session_id TEXT PRIMARY KEY REFERENCES sessions(session_id) ON DELETE CASCADE,
    mode TEXT, saved_at TEXT, incomplete INTEGER DEFAULT 0
);
CREATE TABLE IF NOT EXISTS covers (
    session_id TEXT PRIMARY KEY REFERENCES sessions(session_id) ON DELETE CASCADE,
    photo BLOB NOT NULL, thumbnail BLOB NOT NULL
);
CREATE TABLE IF NOT EXISTS incidents (
    session_id TEXT REFERENCES sessions(session_id) ON DELETE CASCADE,
    reason TEXT NOT NULL, start_sample INTEGER, end_sample INTEGER
);
CREATE TABLE IF NOT EXISTS paints (
    session_id TEXT NOT NULL REFERENCES sessions(session_id) ON DELETE CASCADE,
    utterance_id TEXT NOT NULL, ms INTEGER NOT NULL, PRIMARY KEY(session_id, utterance_id)
);
CREATE TABLE IF NOT EXISTS attempts (
    session_id TEXT REFERENCES sessions(session_id) ON DELETE CASCADE,
    utterance_id TEXT NOT NULL, result TEXT NOT NULL, payload TEXT NOT NULL,
    created_at TEXT NOT NULL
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
            if self._conn.execute("PRAGMA user_version").fetchone()[0] > 1:
                self._conn.close()
                raise RuntimeError("This cookbook needs a newer Miraaz release.")
            if self._path != ":memory:":
                self._conn.execute("PRAGMA journal_mode=WAL")
            self._conn.execute("PRAGMA synchronous=FULL")
            self._conn.execute("PRAGMA foreign_keys=ON")
            self._conn.execute("PRAGMA secure_delete=ON")
            self._conn.executescript(_SCHEMA)
            self._conn.execute("PRAGMA user_version=1")

    def ready(self) -> bool:
        with self._lock:
            try:
                self._conn.execute("SELECT session_id FROM sessions LIMIT 1").fetchone()
                return True
            except sqlite3.Error:
                return False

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

    def _append_revisions(self, session_id: str, result: ApplyResult) -> None:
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

    def create_written(self, result: ApplyResult, evidence: list[Utterance],
                       incomplete: bool) -> None:
        """Create all evidence, journal and projection rows together or none of them."""
        sid = result.state.session_id
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                self.create_session(sid, False)
                self.begin_capture(sid, "written")
                for utt in evidence:
                    if utt.session_id != sid or not self.add_utterance(utt):
                        raise ValueError("Invalid written evidence")
                if incomplete:
                    self.incident(sid, "unfinished")
                self._append_revisions(sid, result)
                self._write_state(result.state)
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise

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
                self._append_revisions(session_id, result)
                self._write_state(result.state)
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise
            return True

    def save_state(self, state: SessionState) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                current = self._conn.execute(
                    "SELECT revision, stopped_at FROM sessions WHERE session_id=?",
                    (state.session_id,)
                ).fetchone()
                if (not current or state.revision != current[0]
                        or (current[1] and not state.stopped)):
                    raise ValueError("Stale session snapshot")
                self._write_state(state)
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise

    def _write_state(self, state: SessionState) -> None:
        """Replace the session row's mutable fields, steps and questions. Caller holds the lock."""
        sid = state.session_id
        # Journal the changed fields alongside the projection. The first write to a legacy
        # session creates a checkpoint, so older revisions need no model-dependent migration.
        first = not self._conn.execute(
            "SELECT 1 FROM changes WHERE session_id=? LIMIT 1", (sid,)
        ).fetchone()
        before = {} if first else self.load_state(sid).model_dump()
        patch = {k: v for k, v in state.model_dump().items() if before.get(k) != v}
        if patch:
            self._conn.execute("INSERT INTO changes(session_id, rev, patch) VALUES(?, ?, ?)",
                               (sid, state.revision, json.dumps(patch, ensure_ascii=False)))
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

    def replay(self, sid: str) -> SessionState:
        """Rebuild a committed card from the journal alone. No inference or live state."""
        with self._lock:
            card: dict[str, object] = {}
            for row in self._conn.execute(
                "SELECT patch FROM changes WHERE session_id=? ORDER BY rev, sequence", (sid,)
            ):
                card.update(json.loads(row[0]))
            if not card:
                raise KeyError(sid)
            return SessionState.model_validate(card)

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

    def begin_capture(self, sid: str, mode: str) -> None:
        with self._lock:
            self._conn.execute("INSERT INTO lifecycle(session_id,mode) VALUES(?,?)", (sid, mode))

    def incident(self, sid: str, reason: str, start: int | None = None,
                 end: int | None = None) -> None:
        with self._lock:
            self._conn.execute("INSERT INTO incidents VALUES(?,?,?,?)", (sid, reason, start, end))

    def recover(self) -> None:
        """Single process startup. Never restart the microphone or re-run pending turns."""
        with self._lock:
            for row in self._conn.execute("SELECT session_id FROM sessions WHERE stopped_at IS NULL"
                                          ).fetchall():
                sid = row[0]
                self.incident(sid, "interrupted")
                state = self.load_state(sid)
                for q in state.questions:
                    if q.status in ("open", "asked"):
                        q.status = "expired"
                state.stopped = True
                self.save_state(state)

    def details(self, sid: str) -> dict[str, object]:
        with self._lock:
            row = self._conn.execute(
                "SELECT stopped_at,pending_utterance_ids,mode,saved_at,incomplete, "
                "EXISTS(SELECT 1 FROM covers c WHERE c.session_id=sessions.session_id) "
                "FROM sessions "
                "LEFT JOIN lifecycle USING(session_id) WHERE session_id=?", (sid,)
            ).fetchone()
            if not row:
                raise KeyError(sid)
            gaps = [dict(r) for r in self._conn.execute(
                "SELECT reason,start_sample,end_sample FROM incidents WHERE session_id=?", (sid,)
            )]
            pending = self._conn.execute(
                "SELECT 1 FROM questions WHERE session_id=? AND status='expired' "
                "AND pending_proposal_json IS NOT NULL LIMIT 1", (sid,)
            ).fetchone()
            incomplete = bool(gaps or pending or json.loads(row[1]) or row[4])
            status = "recording"
            if row[0]:
                status = "incomplete" if incomplete else "saved" if row[3] else "review"
            return {"status": status, "mode": row[2], "saved_at": row[3], "gaps": gaps,
                    "has_cover": bool(row[5])}

    def save_recipe(self, sid: str, revision: int, incomplete: bool) -> dict[str, object]:
        with self._lock:
            state = self.load_state(sid)
            info = self.details(sid)
            if not state.stopped or state.revision != revision:
                raise ValueError("Refresh the recipe before saving.")
            if info["status"] == "incomplete" and not incomplete:
                raise ValueError("Confirm saving an incomplete recipe.")
            if self._conn.execute("SELECT 1 FROM changes WHERE session_id=?", (sid,)).fetchone():
                if self.replay(sid) != state:
                    raise ValueError("Recipe history is inconsistent. Check local storage.")
            if not info["saved_at"]:
                self._conn.execute(
                    "INSERT INTO lifecycle(session_id,saved_at,incomplete) VALUES(?,?,?) "
                    "ON CONFLICT(session_id) DO UPDATE SET saved_at=excluded.saved_at, "
                    "incomplete=excluded.incomplete",
                    (sid, _now_iso(), info["status"] == "incomplete")
                )
            return self.details(sid)

    def evidence(self, sid: str) -> list[Utterance]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT * FROM utterances WHERE session_id=? ORDER BY seq,rowid", (sid,)
            ).fetchall()
            return [Utterance.model_validate(dict(row)) for row in rows]

    def attempt(self, sid: str, uid: str, result: str, trace: dict[str, object]) -> None:
        with self._lock:
            self._conn.execute("INSERT INTO attempts VALUES(?,?,?,?,?)",
                               (sid, uid, result, json.dumps(trace), _now_iso()))

    def paint(self, sid: str, uid: str, ms: int) -> bool:
        with self._lock:
            result = self._conn.execute(
                "INSERT OR IGNORE INTO paints SELECT session_id, id, ? FROM utterances "
                "WHERE session_id=? AND id=?", (ms, sid, uid)
            )
            return result.rowcount == 1

    def attempts(self, sid: str) -> list[dict[str, object]]:
        with self._lock:
            rows = self._conn.execute(
                "SELECT payload,result,ms FROM attempts a LEFT JOIN paints "
                "USING(session_id,utterance_id) WHERE session_id=? ORDER BY a.rowid", (sid,)
            )
            return [dict(json.loads(r[0]), disposition=r[1], visible_ms=r[2]) for r in rows]

    def cover(self, sid: str, thumbnail: bool) -> bytes | None:
        with self._lock:
            sql = ("SELECT thumbnail FROM covers WHERE session_id=?" if thumbnail else
                   "SELECT photo FROM covers WHERE session_id=?")
            row = self._conn.execute(sql, (sid,)).fetchone()
            return bytes(row[0]) if row else None

    def set_cover(self, sid: str, copies: tuple[bytes, bytes]) -> bool:
        with self._lock:
            result = self._conn.execute(
                "INSERT OR REPLACE INTO covers SELECT session_id, ?, ? FROM lifecycle "
                "WHERE session_id=? AND saved_at IS NOT NULL", (*copies, sid)
            )
            return result.rowcount == 1

    def clear_cover(self, sid: str) -> None:
        with self._lock:
            self._conn.execute("DELETE FROM covers WHERE session_id=?", (sid,))

    def purge(self, sid: str) -> None:
        with self._lock:
            self._conn.execute("BEGIN IMMEDIATE")
            try:
                for table in ("questions", "steps", "revisions", "utterances", "sessions"):
                    self._conn.execute(
                        f"DELETE FROM {table} WHERE session_id=?", (sid,)  # noqa: S608
                    )
                self._conn.execute("COMMIT")
            except BaseException:
                self._conn.execute("ROLLBACK")
                raise
