"""Exercise the release pipeline with labelled fixture text in disposable storage."""
from __future__ import annotations

import json
import tempfile
from contextlib import closing
from pathlib import Path

from server.contracts import Utterance
from server.pdf import Language, render
from server.pipeline import AgentFn, RealPipeline
from server.store import Store

ROOT = Path(__file__).resolve().parents[1]


def require(condition: bool, message: str) -> None:
    if not condition:
        raise RuntimeError(message)


async def check_recipe(data: Path, agent: AgentFn | None) -> dict[str, int | str]:
    """Check the actual agent's decisions when enabled. Never log its raw output."""
    fixture = json.loads((ROOT / "fixtures/halwa.json").read_bytes())
    sid = "preflight"
    with tempfile.TemporaryDirectory(dir=data, prefix=".check-") as scratch:
        db = Path(scratch) / "check.db"
        with closing(Store(db)) as store:
            pipeline = RealPipeline(store, agent)
            await pipeline.start(sid, False)
            store.begin_capture(sid, "replay")
            last = 0
            for seq, line in enumerate(fixture["lines"]):
                ms = line["t_ms"]
                if line["source"] == "assistant":
                    questions = await pipeline.tick(sid, ms, last)
                    require(any(d.question and d.question.text == line["text"] for d in questions),
                            "Readiness question did not match the demo.")
                    continue
                utt = Utterance(id=line["id"], session_id=sid, seq=seq, text=line["text"],
                                start_ms=ms, end_ms=ms + 500, segment_key=line["id"],
                                origin="replay")
                deltas = await pipeline.handle_final(utt)
                for delta in deltas:
                    if delta.type in {"pending", "rejected"}:
                        reason = delta.reason or delta.type
                        field = (delta.trace or {}).get("conflict_field")
                        if field:
                            reason = f"{reason}: {field}"
                        raise RuntimeError(f"Demo statement {seq + 1} needs review ({reason}).")
                last = utt.end_ms
            state = await pipeline.stop(sid)
            require([(s.ingredient, s.qty) for s in state.steps] ==
                    [("ghee", 2.5), ("gajar", None), ("doodh", None)],
                    "Unexpected corrected amounts or order.")
            require("paani wapas" in (state.steps[2].cue_text or ""), "Missing cooking cue.")
            corrections = [r for r in store.history(sid) if r.field == "qty"]
            source = "agent" if agent else "rules"
            require([(r.step_id, r.old_value, r.new_value, r.decided_by) for r in corrections]
                    == [("s1", 2, 2.5, source)], "Correction history mismatch.")
            trace = next((t for t in store.attempts(sid)
                          if t["utterance_id"] == corrections[0].utterance_id), {})
            require(trace.get("decided_by") == source and trace.get("validation") == "accepted",
                    "Correction trace missing.")
            if agent:
                offered = trace.get("allowed_entries")
                raw = trace.get("agent_raw")
                require(isinstance(offered, list) and "e1" in offered and isinstance(raw, str)
                        and json.loads(raw).get("entry_id") == "e1",
                        "Agent did not select the offered correction.")
            store.save_recipe(sid, state.revision, False)
        with closing(Store(db)) as reopened:
            require(reopened.replay(sid) == reopened.load_state(sid) == state,
                    "Reopened recipe differs from the journal.")
            info = reopened.details(sid)
            languages: tuple[Language, ...] = ("en", "hi", "ur")
            for lang in languages:
                require(render(state, info, None, lang).startswith(b"%PDF-"),
                        "PDF export failed.")
            reopened.purge(sid)
            require(not reopened.list_sessions(), "Test cleanup failed.")
    return {"correction": source, "steps": len(state.steps), "pdfs": len(languages)}
