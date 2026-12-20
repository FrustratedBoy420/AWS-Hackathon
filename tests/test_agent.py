"""Exercise the real Strands provider with a simulated local SSE response."""
import asyncio
import json
from unittest.mock import patch

import httpx

from server.agent import LocalAgent
from server.pipeline import RealPipeline
from server.store import Store
from tests.test_agent_context import state, utt


def test_strands_schema_retry_and_correction() -> None:
    calls = []
    line = utt("Ghee do nahi, dhai chamach tha.")
    answer = json.dumps(dict(op="correct", entry_id="e1", amount_text="dhai",
                             quote=line.text, unit="chamach"))

    async def respond(client: httpx.AsyncClient, request: httpx.Request, **kw: object
                      ) -> httpx.Response:
        assert str(request.url) == "http://127.0.0.1:8787/v1/chat/completions"
        calls.append(json.loads(request.content))
        if len(calls) == 1:
            raise httpx.ReadTimeout("timeout")
        chunks = [{"choices": [{"index": 0, "delta": {"role": "assistant", "content": answer},
                                "finish_reason": None}]},
                  {"choices": [{"index": 0, "delta": {}, "finish_reason": "stop"}]}]
        body = "".join(f"data: {json.dumps(c)}\n\n" for c in chunks) + "data: [DONE]\n\n"
        return httpx.Response(200, text=body, request=request)

    with patch.object(httpx.AsyncClient, "send", respond):
        assert LocalAgent(port=8787)(state(), line) == answer
    assert len(calls) == 2
    assert calls[1]["temperature"] == 0
    assert "e1" in json.dumps(calls[1]["json_schema"])
    assert len(calls[1]["messages"]) == 2


def test_invented_unit_cannot_write() -> None:
    line = utt("Do chamach ghee daala.")
    raw = json.dumps(dict(op="add", action="daalna", quote=line.text, phase="completed",
                          ingredient="ghee", amount_text="Do", unit="kilo"))
    pipeline = RealPipeline(Store(":memory:"), lambda s, u: raw)
    asyncio.run(pipeline.start("t", False))
    result = asyncio.run(pipeline.handle_final(line))
    assert result[-1].type == "pending"
    assert pipeline.load("t")[1] == []


def test_timeout_retries_once_then_pending() -> None:
    calls = 0

    async def stall(*args: object, **kwargs: object) -> None:
        nonlocal calls
        calls += 1
        await asyncio.sleep(5)

    pipeline = RealPipeline(Store(":memory:"), LocalAgent(timeout=0.15))
    asyncio.run(pipeline.start("t", False))
    with patch.object(httpx.AsyncClient, "send", stall):
        result = asyncio.run(pipeline.handle_final(utt("Do chamach ghee daala.")))
    assert calls == 2
    assert result[-1].type == "pending"
    assert pipeline.load("t")[1] == []


def test_dish_is_metadata_and_rules_get_credit() -> None:
    line = utt("Aaj gajar ka halwa bana rahe hain.")
    raw = json.dumps(dict(op="no_change", quote=line.text, reason="dish title"))
    pipeline = RealPipeline(Store(":memory:"), lambda s, u: raw)
    asyncio.run(pipeline.start("t", False))
    result = asyncio.run(pipeline.handle_final(line))
    st, history = pipeline.load("t")
    assert st.dish and not st.steps
    assert history[-1].decided_by == "rules"
    assert result[-1].trace["decided_by"] == "rules"


def test_compound_action_keeps_the_cooking_verb_and_guard() -> None:
    line = utt("Ab pyaaz daal ke bhuno.")

    async def check(action: str) -> None:
        raw = json.dumps(dict(op="add", quote=line.text, phase="instruction",
                              action=action, ingredient="pyaaz"))
        pipeline = RealPipeline(Store(":memory:"), lambda s, u: raw)
        await pipeline.start("t", False)
        result = await pipeline.handle_final(line)
        steps = pipeline.load("t")[0].steps
        if action == "daal ke bhuno":
            assert result[-1].type == "state"
            assert [(s.action, s.kind) for s in steps] == [("bhunna", "cook")]
        else:
            assert result[-1].type == "pending"
            assert not steps

    for action in ("daal ke bhuno", "daalo", "daal ke ubalo"):
        asyncio.run(check(action))


def test_model_amount_requires_a_whole_word_with_its_spoken_unit() -> None:
    from server import adapter
    from server.contracts import Proposal, Rejection, SessionState

    def parse(phrase: str, amount: str, unit: str | None) -> Proposal | Rejection:
        line = utt(phrase)
        raw = json.dumps(dict(op="add", quote=line.text, phase="instruction",
                              action="add", ingredient="sugar", amount_text=amount,
                              **({"unit": unit} if unit else {})))
        return adapter.from_model(raw, SessionState(session_id="t"), line)

    for words, amount, unit, qty, maximum in [
        ("Add a spoon of sugar.", "a", "spoon", 1, None),
        ("Add a spoon of sugar.", "a spoon", None, 1, None),
        ("Add two and a half cups of sugar.", "two and a half", "cups", 2.5, None),
        ("Add 2 to 3 cups of sugar.", "2 to 3", "cups", 2, 3),
    ]:
        proposal = parse(words, amount, unit)
        assert isinstance(proposal, Proposal)
        assert (proposal.qty, proposal.qty_max, proposal.amount_text) == (qty, maximum, amount)
    assert isinstance(parse("Add 12 cups of sugar.", "2", "cups"), Rejection)
    assert isinstance(parse("Add sugar.", "a", "spoon"), Rejection)


def test_hindi_set_aside_and_infinitive_instruction() -> None:
    from server import adapter, rules

    line = utt("तीन आलू अलग रख दिए।")
    expected = rules.propose(state(), line)
    assert expected and expected.action == "reserve"
    raw = json.dumps(dict(op="add", quote=line.text, phase="completed", amount_text="तीन",
                          action="अलग रख दिए", ingredient="आलू"))
    parsed = adapter.from_model(raw, state(), line)
    assert getattr(parsed, "action", None) == "reserve"
    command = rules.propose(state().model_copy(update={"questions": []}),
                            utt("तेल गरम हो जाए तब नमक डालना।"))
    assert command and command.phase == "instruction"
