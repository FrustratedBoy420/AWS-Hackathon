from pathlib import Path

import pytest

from server.contracts import ApplyResult, Question, Revision, SessionState, Step, Utterance
from server.store import Store


def utt(n: int, sid: str = "sess1", key: str | None = None) -> Utterance:
    return Utterance(
        id=f"u{n}",
        session_id=sid,
        seq=n,
        text=f"line {n}",
        start_ms=n * 1000,
        end_ms=n * 1000 + 900,
        origin="replay",
        segment_key=key or f"seg{n}",
    )


def step(n: int, **kw: object) -> Step:
    base: dict[str, object] = {
        "id": f"s{n}",
        "ord": n,
        "kind": "add",
        "action": "daalna",
        "ingredient": "ghee",
        "qty": 2.0,
        "unit": "chamach",
        "evidence_ids": [f"u{n}"],
    }
    base.update(kw)
    return Step(**base)  # type: ignore[arg-type]


def rev(n: int, step_id: str | None, old: str | float | None, new: str | float | None) -> Revision:
    return Revision(
        rev=n,
        op="add" if old is None else "correct",
        step_id=step_id,
        field="step" if old is None else "qty",
        old_value=old,
        new_value=new,
        utterance_id=f"u{n}",
        decided_by="rules",
        proposal_json='{"op": "x"}',
    )


def first_result(sid: str = "sess1") -> ApplyResult:
    state = SessionState(
        session_id=sid,
        dish="gajar ka halwa",
        revision=2,
        steps=[step(1), step(2, ingredient="gajar", qty=None, unit=None, kind="cook")],
        questions=[
            Question(id="q1", kind="cue", target_step_id="s2", text="Kaise pata chala?"),
            Question(id="q2", kind="clarify", text="Which?", options=["s1", "s2"]),
        ],
        pending_utterance_ids=["u9"],
    )
    return ApplyResult(state=state, revisions=[rev(1, "s1", None, "ghee"), rev(2, "s2", None, 1.0)])


@pytest.fixture
def store() -> Store:
    s = Store(":memory:")
    s.create_session("sess1", clips_allowed=True)
    return s


def test_create_session(store: Store) -> None:
    state = store.load_state("sess1")
    assert state == SessionState(session_id="sess1", clips_allowed=True)
    with pytest.raises(KeyError):
        store.load_state("nope")


def test_add_utterance_dedupes_segment_key(store: Store) -> None:
    assert store.add_utterance(utt(1)) is True
    assert store.add_utterance(utt(2, key="seg1")) is False
    assert store.get_utterance("u2") is None
    assert store.get_utterance("u1") == utt(1)
    store.create_session("other", clips_allowed=False)
    assert store.add_utterance(utt(3, sid="other", key="seg1")) is True
    store.set_clip("u1", "data/clips/u1.wav")
    got = store.get_utterance("u1")
    assert got is not None and got.clip_path == "data/clips/u1.wav"


def test_commit_matching_and_stale_revision(store: Store) -> None:
    result = first_result()
    assert store.commit("sess1", 0, result) is True
    assert store.load_state("sess1") == result.state

    stale = ApplyResult(
        state=result.state.model_copy(update={"revision": 3, "dish": "other"}, deep=True),
        revisions=[rev(3, "s1", 2.0, 2.5)],
    )
    assert store.commit("sess1", 0, stale) is False
    assert store.load_state("sess1") == result.state
    assert len(store.history("sess1")) == 2
    assert store.commit("nosuch", 0, result) is False


def test_history_order_and_step_filter(store: Store) -> None:
    store.commit("sess1", 0, first_result())
    assert [r.rev for r in store.history("sess1")] == [1, 2]
    only_s2 = store.history("sess1", step_id="s2")
    assert [r.rev for r in only_s2] == [2]
    assert only_s2[0].new_value == 1.0 and isinstance(only_s2[0].new_value, float)
    assert store.history("sess1")[0].new_value == "ghee"


def test_revisions_not_rewritten_by_later_correction(store: Store) -> None:
    first = first_result()
    store.commit("sess1", 0, first)
    before = store.history("sess1")
    corrected = first.state.model_copy(deep=True)
    corrected.revision = 3
    corrected.steps[0].qty = 2.5
    second = ApplyResult(state=corrected, revisions=[rev(3, "s1", 2.0, 2.5)])
    assert store.commit("sess1", 2, second) is True
    after = store.history("sess1")
    assert after[:2] == before
    assert after[2].old_value == 2.0 and after[2].new_value == 2.5
    assert store.load_state("sess1") == corrected


def test_save_state_question_status_change(store: Store) -> None:
    first = first_result()
    store.commit("sess1", 0, first)
    changed = first.state.model_copy(deep=True)
    changed.questions[0].status = "asked"
    changed.questions[0].asked_at_ms = 5000
    store.save_state(changed)
    loaded = store.load_state("sess1")
    assert loaded == changed
    assert [q.id for q in loaded.questions] == ["q1", "q2"]
    assert len(store.history("sess1")) == 2


def test_reopen_from_file(tmp_path: Path) -> None:
    path = tmp_path / "miraaz.db"
    s1 = Store(path)
    s1.create_session("sess1", clips_allowed=False)
    result = first_result()
    assert s1.commit("sess1", 0, result)
    s1.add_utterance(utt(1))
    hist = s1.history("sess1")
    s1.close()

    s2 = Store(path)
    assert s2.load_state("sess1") == result.state
    assert s2.history("sess1") == hist
    assert s2.get_utterance("u1") == utt(1)
    assert s2.add_utterance(utt(5, key="seg1")) is False
    s2.close()


def test_list_and_stop_sessions(store: Store) -> None:
    store.commit("sess1", 0, first_result())
    store.create_session("sess2", clips_allowed=False)
    summaries = {s.session_id: s for s in store.list_sessions()}
    assert set(summaries) == {"sess1", "sess2"}
    assert summaries["sess1"].steps == 2
    assert summaries["sess1"].dish == "gajar ka halwa"
    assert summaries["sess2"].stopped_at is None
    store.stop_session("sess1")
    summaries = {s.session_id: s for s in store.list_sessions()}
    assert summaries["sess1"].stopped_at is not None
    assert summaries["sess2"].stopped_at is None
    assert store.load_state("sess1").stopped is True


def test_phase_and_amount_text_survive_reopen(tmp_path: Path) -> None:
    path = tmp_path / "phase.db"
    s1 = Store(path)
    s1.create_session("sess1", clips_allowed=False)
    state = SessionState(
        session_id="sess1",
        revision=1,
        steps=[
            step(1, phase="planned", amount_text="dhai", qty=2.5),
            step(2, phase="instruction", amount_text="teen chaar", qty=3.0, qty_max=4.0),
            step(3, amount_text=None),
        ],
    )
    assert s1.commit("sess1", 0, ApplyResult(state=state, revisions=[rev(1, "s1", None, "ghee")]))
    s1.close()
    s2 = Store(path)
    loaded = s2.load_state("sess1")
    assert loaded == state
    assert [s.phase for s in loaded.steps] == ["planned", "instruction", "completed"]
    assert [s.amount_text for s in loaded.steps] == ["dhai", "teen chaar", None]
    s2.close()
