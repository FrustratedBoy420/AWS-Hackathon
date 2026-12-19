from __future__ import annotations

from server import cuepolicy
from server.contracts import Proposal, Question, SessionState, Step


def step(
    n: int, kind: str, action: str, ingredient: str | None, cue_text: str | None = None
) -> Step:
    return Step(
        id=f"s{n}",
        ord=n,
        kind=kind,  # type: ignore[arg-type]
        action=action,
        ingredient=ingredient,
        cue_text=cue_text,
    )


def q(qid: str, status: str, target: str = "s2") -> Question:
    return Question(
        id=qid,
        kind="cue",
        target_step_id=target,
        text="x",
        status=status,  # type: ignore[arg-type]
        opened_at_ms=10,
    )


def state(steps: list[Step], questions: list[Question] | None = None) -> SessionState:
    return SessionState(session_id="sess", steps=steps, questions=questions or [])


def add(transition: bool = True, cue_text: str | None = None) -> Proposal:
    return Proposal(
        op="add",
        utterance_id="u2",
        base_revision=1,
        evidence_span="Ab",
        transition=transition,
        cue_text=cue_text,
    )


def pyaaz_tamatar() -> SessionState:
    return state([step(1, "cook", "bhunna", "pyaaz"), step(2, "add", "daalna", "tamatar")])


def test_control_a_pyaaz_then_tamatar_opens_question() -> None:
    st = pyaaz_tamatar()
    got = cuepolicy.maybe_open(st, add(), now_ms=5000)
    assert got is not None
    assert got.id == "q1"
    assert got.kind == "cue"
    assert got.status == "open"
    assert got.target_step_id == "s2"
    assert got.opened_at_ms == 5000
    assert got.text == "Tamatar daalne se pehle kaise pata chala ki pyaaz taiyaar tha?"


def test_control_b_stated_cue_opens_none() -> None:
    cue = "Tamatar tab daalo jab pyaaz golden ho jaaye"
    assert cuepolicy.maybe_open(pyaaz_tamatar(), add(cue_text=cue), 5000) is None


def test_control_c_ghee_then_gajar_bhuno_opens_none() -> None:
    st = state([step(1, "add", "daalna", "ghee"), step(2, "cook", "bhunna", "gajar")])
    assert cuepolicy.maybe_open(st, add(), 5000) is None


def test_no_transition_or_non_add_opens_none() -> None:
    st = pyaaz_tamatar()
    assert cuepolicy.maybe_open(st, add(transition=False), 5000) is None
    p = add().model_copy(update={"op": "correct"})
    assert cuepolicy.maybe_open(st, p, 5000) is None


def test_single_step_opens_none() -> None:
    assert cuepolicy.maybe_open(state([step(1, "cook", "bhunna", "gajar")]), add(), 1) is None


def test_no_second_question_while_open_or_asked() -> None:
    for status in ("open", "asked"):
        st = pyaaz_tamatar()
        st.questions = [q("q1", status, target="s1")]
        assert cuepolicy.maybe_open(st, add(), 5000) is None


def test_no_question_twice_for_same_target() -> None:
    for status in ("answered", "skipped", "expired"):
        st = pyaaz_tamatar()
        st.questions = [q("q1", status, target="s2")]
        assert cuepolicy.maybe_open(st, add(), 5000) is None


def test_next_free_id_across_all_questions() -> None:
    st = pyaaz_tamatar()
    st.questions = [q("q1", "answered", target="s1"), q("q3", "skipped", target="s0")]
    got = cuepolicy.maybe_open(st, add(), 5000)
    assert got is not None
    assert got.id == "q2"


def test_maybe_open_does_not_mutate_state() -> None:
    st = pyaaz_tamatar()
    before = st.model_copy(deep=True)
    cuepolicy.maybe_open(st, add(), 5000)
    assert st == before


def test_due_before_quiet_returns_none() -> None:
    st = state([], [q("q1", "open")])
    assert cuepolicy.due(st, now_ms=12999, last_speech_end_ms=10000) is None


def test_due_at_or_after_quiet_returns_asked() -> None:
    st = state([], [q("q1", "open")])
    before = st.model_copy(deep=True)
    for now in (13000, 20000):
        got = cuepolicy.due(st, now_ms=now, last_speech_end_ms=10000)
        assert got is not None
        assert got.id == "q1"
        assert got.status == "asked"
        assert got.asked_at_ms == now
    assert st == before
    assert st.questions[0].status == "open"
    assert st.questions[0].asked_at_ms is None


def test_due_custom_quiet_ms() -> None:
    st = state([], [q("q1", "open")])
    assert cuepolicy.due(st, 11000, 10000, quiet_ms=1000) is not None
    assert cuepolicy.due(st, 10999, 10000, quiet_ms=1000) is None


def test_due_ignores_non_open() -> None:
    for status in ("asked", "answered", "skipped", "expired"):
        st = state([], [q("q1", status)])
        assert cuepolicy.due(st, 99999, 0) is None


def test_expire_all_only_open_and_asked() -> None:
    st = state(
        [],
        [
            q("q1", "open"),
            q("q2", "asked"),
            q("q3", "answered"),
            q("q4", "skipped"),
            q("q5", "expired"),
        ],
    )
    before = st.model_copy(deep=True)
    got = cuepolicy.expire_all(st)
    assert [x.id for x in got] == ["q1", "q2"]
    assert all(x.status == "expired" for x in got)
    assert st == before


def test_expire_all_empty() -> None:
    assert cuepolicy.expire_all(state([])) == []


def test_question_text_doodh_after_gajar() -> None:
    text = cuepolicy.question_text(
        step(2, "add", "daalna", "doodh"), step(1, "cook", "bhunna", "gajar")
    )
    assert text == "Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi?"


def test_question_text_tamatar_after_pyaaz() -> None:
    text = cuepolicy.question_text(
        step(2, "add", "daalna", "tamatar"), step(1, "cook", "bhunna", "pyaaz")
    )
    assert text == "Tamatar daalne se pehle kaise pata chala ki pyaaz taiyaar tha?"


def test_question_text_cook_kind_new_step() -> None:
    text = cuepolicy.question_text(
        step(2, "cook", "bhunna", None), step(1, "cook", "bhunna", "pyaaz")
    )
    assert text == "Bhoonne se pehle kaise pata chala ki pyaaz taiyaar tha?"


def test_due_none_while_finals_queued() -> None:
    st = state([], [q("q1", "open")])
    assert cuepolicy.due(st, 99999, 0, queued_finals=1) is None
    assert cuepolicy.due(st, 99999, 0, queued_finals=0) is not None


def asked_q(qid: str, at: int | None) -> Question:
    return q(qid, "asked").model_copy(update={"asked_at_ms": at})


def test_expire_stale_timeout_boundary() -> None:
    st = state([], [asked_q("q1", 1000)])
    before = st.model_copy(deep=True)
    assert cuepolicy.expire_stale(st, now_ms=30999) == []
    got = cuepolicy.expire_stale(st, now_ms=31000)
    assert [x.id for x in got] == ["q1"]
    assert got[0].status == "expired"
    assert st == before


def test_expire_stale_only_asked() -> None:
    st = state(
        [],
        [
            q("q1", "open"),
            q("q2", "answered"),
            q("q3", "skipped"),
            q("q4", "expired"),
            asked_q("q5", None),
            asked_q("q6", 0),
        ],
    )
    assert [x.id for x in cuepolicy.expire_stale(st, now_ms=100000)] == ["q6"]
    assert [x.id for x in cuepolicy.expire_stale(st, 5000, timeout_ms=5000)] == ["q6"]
