"""RealPipeline: store + rules guard + optional agent + reducer + cue policy."""

from __future__ import annotations

import asyncio
import json
from pathlib import Path

from server.contracts import SessionState, Utterance
from server.pipeline import RealPipeline
from server.store import Store
from tests.harness import load

HALWA = load("halwa.json")


def utt(sid: str, uid: str, text: str, t: int = 0, source: str = "cook") -> Utterance:
    return Utterance(id=uid, session_id=sid, seq=int(t / 1000), text=text, start_ms=t,
                     end_ms=t + 1500, source=source, origin="typed",  # type: ignore[arg-type]
                     segment_key=uid)


async def run_demo(p: RealPipeline, sid: str) -> SessionState:
    await p.start(sid, clips_allowed=False)
    for line in HALWA["lines"]:
        if line["source"] == "assistant":
            await p.tick(sid, line["t_ms"], line["t_ms"] - 5000)
        await p.handle_final(utt(sid, line["id"], line["text"], line["t_ms"], line["source"]))
    state, _ = p.load(sid)
    return state


def test_demo_rules_fallback_survives_restart(tmp_path: Path) -> None:
    db = tmp_path / "m.db"
    p = RealPipeline(Store(db))
    state = asyncio.run(run_demo(p, "s1"))
    assert [(s.ingredient, s.qty) for s in state.steps] == [
        ("ghee", 2.5), ("gajar", None), ("doodh", None)]
    assert "paani wapas" in (state.steps[2].cue_text or "")
    asyncio.run(p.stop("s1"))
    p.store.close()

    reopened = RealPipeline(Store(db))
    st2, history = reopened.load("s1")
    assert st2.steps == state.steps and st2.stopped
    qty = [r for r in history if r.field == "qty"]
    assert [(r.old_value, r.new_value, r.utterance_id, r.decided_by) for r in qty] == [
        (2.0, 2.5, "h4", "rules")]


def test_duplicate_delivery_writes_once() -> None:
    p = RealPipeline(Store(":memory:"))

    async def go() -> list[str]:
        await p.start("d", False)
        u = utt("d", "u1", "Do chamach ghee daala.")
        a = await p.handle_final(u)
        b = await p.handle_final(u)
        return [d.type for d in a] + [f"{d.type}:{d.reason}" for d in b]

    assert asyncio.run(go()) == ["utterance", "state", "rejected:duplicate"]
    assert len(p.load("d")[0].steps) == 1


def test_agent_named_correction_is_used_and_labelled() -> None:
    h4 = "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha."

    def agent(state: SessionState, u: Utterance) -> str:
        if "nahi" in u.text:
            return json.dumps({"op": "correct", "quote": h4, "entry_id": "e1",
                               "amount_text": "dhai", "unit": "chamach"})
        return json.dumps({"op": "add", "quote": u.text, "action": "daalna",
                           "ingredient": "ghee", "amount_text": "Do", "unit": "chamach",
                           "phase": "completed"})

    p = RealPipeline(Store(":memory:"), agent)

    async def go() -> list[object]:
        await p.start("a", False)
        await p.handle_final(utt("a", "u1", "Do chamach ghee daala."))
        return await p.handle_final(utt("a", "u2", h4, 5000))

    deltas = asyncio.run(go())
    state, history = p.load("a")
    assert state.steps[0].qty == 2.5
    assert history[-1].decided_by == "agent"
    trace = deltas[-1].trace  # type: ignore[attr-defined]
    assert trace["mode"] == "agent with rules guard" and trace["validation"] == "accepted"


def test_agent_disagreement_and_bad_output_write_nothing() -> None:
    outputs = iter([
        json.dumps({"op": "add", "quote": "Ghee mat daalna.", "action": "daalna",
                    "ingredient": "ghee", "phase": "completed"}),  # rules say negation
        "not json",
    ])
    p = RealPipeline(Store(":memory:"), lambda s, u: next(outputs))

    async def go() -> list[str | None]:
        await p.start("b", False)
        a = await p.handle_final(utt("b", "u1", "Ghee mat daalna."))
        b = await p.handle_final(utt("b", "u2", "Do chamach ghee daala.", 3000))
        return [a[-1].reason, b[-1].reason]

    assert asyncio.run(go()) == ["guard_disagreement", "unexpected_output"]
    state, history = p.load("b")
    assert state.steps == [] and history == []
    assert state.pending_utterance_ids == ["u1", "u2"]


def test_question_waits_for_quiet_and_queue() -> None:
    p = RealPipeline(Store(":memory:"))

    async def go() -> tuple[int, int, str]:
        await p.start("q", False)
        for i, text in enumerate(["Do chamach ghee daala.", "Ab gajar daal ke bhuno.",
                                  "Ab doodh daalo."]):
            await p.handle_final(utt("q", f"u{i}", text, i * 5000))
        early = await p.tick("q", 11_000, 10_000)  # 1 s after speech: too soon
        later = await p.tick("q", 14_000, 10_000)
        return len(early), len(later), later[0].question.status  # type: ignore[union-attr]

    assert asyncio.run(go()) == (0, 1, "asked")


def test_fragment_is_held_then_joined() -> None:
    p = RealPipeline(Store(":memory:"))

    async def go() -> str | None:
        await p.start("f", False)
        await p.handle_final(utt("f", "u1", "Do chamach ghee daala."))
        held = await p.handle_final(utt("f", "u2", "Nahi, do nahi", 3000))
        await p.handle_final(utt("f", "u3", "dhai chamach.", 4000))
        return held[-1].reason

    assert asyncio.run(go()) == "fragment"
    state, history = p.load("f")
    assert state.steps[0].qty == 2.5 and state.steps[0].evidence_ids == ["u1", "u3", "u2"]


def test_repeated_amount_asks_then_resolves() -> None:
    p = RealPipeline(Store(":memory:"))

    async def go(reply: str) -> SessionState:
        sid = f"r-{reply}"
        await p.start(sid, False)
        await p.handle_final(utt(sid, f"{sid}1", "Do chamach ghee daala."))
        await p.handle_final(utt(sid, f"{sid}2", "Do chamach ghee daala.", 3000))
        mid, _ = p.load(sid)
        assert len(mid.steps) == 1 and mid.questions[-1].kind == "clarify"
        await p.handle_final(utt(sid, f"{sid}3", reply, 6000))
        return p.load(sid)[0]

    again = asyncio.run(go("Haan, phir se daala."))
    assert len(again.steps) == 2 and again.questions[-1].status == "answered"
    same = asyncio.run(go("Nahi, wahi tha."))
    assert len(same.steps) == 1 and same.questions[-1].status == "answered"


def test_repeated_amount_confirm_adds() -> None:
    p = RealPipeline(Store(":memory:"))

    async def go() -> SessionState:
        await p.start("c", False)
        await p.handle_final(utt("c", "u1", "Do chamach ghee daala."))
        await p.handle_final(utt("c", "u2", "Do chamach ghee daala.", 3000))
        qid = p.load("c")[0].questions[-1].id
        await p.confirm("c", qid, True)
        return p.load("c")[0]

    st = asyncio.run(go())
    assert len(st.steps) == 2 and st.steps[1].evidence_ids[0] == "u2"
