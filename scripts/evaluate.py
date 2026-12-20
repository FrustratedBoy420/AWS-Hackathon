"""Local fixture and consented-clip evaluation. Never print model outputs or transcripts."""
from __future__ import annotations

import argparse
import asyncio
import json
import math
import statistics
import time
import wave
from collections import Counter
from collections.abc import Iterator
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from server.asr import HOTWORDS
from server.contracts import Utterance
from server.pipeline import AgentFn, RealPipeline
from server.store import Store
from tests.harness import Driver, check, load, state_from

ROOT = Path(__file__).resolve().parents[1]
SMOKE = (
    "pit_smoke01_add_completed", "bare_correction_current", "owner03_fragment_join",
    "owner04_inline_repair", "owner12_no_punctuation", "two_ghee_ambiguous",
    "owner07_nahi_dahi", "owner08_dahi_instruction", "new_instruction_not_correction",
    "owner10_ghee_mat", "owner11_kal_planned", "owner12_no_punctuation",
)
CONTROLS = ("control_two_statements", "control_known_cue_tab", "opening_step_no_question",
            "hypothetical", "neg_past")
PITFALLS = ("pit_hypothetical_onion", "pit_negation_existing_ghee", "pit_question_no_punct",
            "pit_previous_batch", "pit_other_cook_devanagari", "pit_reported_question")


@dataclass
class Case:
    group: str
    number: str
    texts: list[str]
    given: dict[str, Any]
    expect: dict[str, Any]

    @property
    def label(self) -> str:
        return f"{self.group}-{self.number}"


def suite() -> Iterator[Case]:
    owner = json.loads((ROOT / "references/contracts/cases.json").read_text("utf-8"))
    fixtures = {c["id"]: c for name in ("edge.json", "pitfalls.json") for c in load(name)["cases"]}
    for key, (number, _, lines, _) in zip(SMOKE, owner["smoke"], strict=True):
        given, expect = fixtures[key]["given"], fixtures[key]["expect"]
        if number == "09":  # Owner starts after ghee, edge fixture also has carrots.
            given = {"steps": given["steps"][:1]}
            expect = {**expect, "steps": [expect["steps"][0], expect["steps"][-1]]}
        yield Case("smoke", number, lines, given, expect)
    for i, (key, (text, _)) in enumerate(zip(CONTROLS, owner["controls"], strict=True), 1):
        expect = fixtures[key]["expect"]
        if i == 3:
            expect = {**expect, "steps": expect["steps"][-1:]}
        yield Case("control", str(i), [text], {}, expect)
    for i, key in enumerate(PITFALLS, 1):
        case = fixtures[key]
        yield Case("pitfall", str(i), [case["text"]], case["given"], case["expect"])


@dataclass
class Result:
    label: str
    outcome: str
    milliseconds: int


async def evaluate(case: Case, agent: AgentFn | None, texts: list[str] | None = None) -> Result:
    store = Store(":memory:")
    try:
        before = state_from(case.given)
        store.create_session(before.session_id, False)
        store.save_state(before)
        pipeline = RealPipeline(store, agent)
        driver = Driver(before)
        pending = set()
        t0 = time.perf_counter()
        for i, text in enumerate(case.texts if texts is None else texts):
            if not text.strip():
                pending.add("empty")
                continue
            u = Utterance(id=f"u{i+1}", session_id=before.session_id, seq=i+1, text=text,
                          segment_key=str(i), origin="typed", start_ms=i*3000, end_ms=i*3000+1500)
            for d in await pipeline.handle_final(u):
                if d.type in ("pending", "rejected") and d.reason != "fragment":
                    pending.add(d.reason)
                if d.trace and d.trace.get("validation") == "accepted":
                    choice = d.trace.get("agent" if d.trace["decided_by"] == "agent" else "rules")
                    if isinstance(choice, dict):
                        driver.last_op = choice["op"]
        elapsed = round((time.perf_counter() - t0) * 1000)
        driver.state, driver.revisions = pipeline.load(before.session_id)
        errors = check(driver, before, case.expect, case.label)
        writes = [r for r in driver.revisions if r.field != "question"]
        if errors and writes:
            outcome = "wrong_write"
        elif "unexpected_output" in pending:
            outcome = "invalid"
        elif pending or errors:
            outcome = "missed"
        elif driver.last_op == "clarify":
            outcome = "clarified"
        else:
            outcome = "correct"
        return Result(case.label, outcome, elapsed)
    finally:
        store.close()


def read_clip(path: Path) -> bytes:
    with wave.open(str(path)) as src:
        if (src.getframerate(), src.getnchannels(), src.getsampwidth()) != (16000, 1, 2):
            raise ValueError(f"{path.name} must be 16 kHz mono PCM16")
        pcm = src.readframes(src.getnframes())
        if not pcm or len(pcm) != 2 * src.getnframes():
            raise ValueError(f"{path.name} is empty or truncated")
        return pcm


def report(label: str, rows: list[Result]) -> bool:
    counts = Counter(r.outcome for r in rows)
    for r in rows:
        print(f"{label} {r.label} {r.outcome} {r.milliseconds} ms")
    warm = [r.milliseconds for r in rows[1:]]
    p95 = sorted(warm)[math.ceil(len(warm) * .95) - 1]
    print(f"{label} n={len(rows)} {dict(counts)} first={rows[0].milliseconds} ms "
          f"warm median={statistics.median(warm)} ms p95={p95} ms max={max(warm)} ms")
    return counts["correct"] + counts["clarified"] == len(rows)


async def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--agent-port", type=int, help="Enable local Strands on this llama-server port")
    parser.add_argument("--clips", type=Path, help="Compare 01.wav through 12.wav across four ASR settings")
    args = parser.parse_args()
    agent = None
    mode = "rules"
    if args.agent_port is not None:
        from server.agent import LocalAgent

        agent = LocalAgent(args.agent_port)
        mode = "strands"
    if not args.clips:
        rows = [await evaluate(c, agent) for c in suite()]
        return int(not report(f"text/{mode}", rows))

    cases = [c for c in suite() if c.group == "smoke"]
    files = [args.clips / f"{c.number}.wav" for c in cases]
    if missing := [f.name for f in files if not f.is_file()]:
        parser.error("Missing consented clips: " + ", ".join(missing))
    clips = [read_clip(f) for f in files]
    model_dir = ROOT / "models/faster-whisper-small"
    if not (model_dir / "model.bin").is_file():
        parser.error("Run python scripts/fetch_models.py whisper first")
    import numpy as np
    from faster_whisper import WhisperModel

    model = WhisperModel(str(model_dir), device="cpu", compute_type="int8", local_files_only=True)
    passed = True
    for language in (None, "hi"):
        for words in (None, HOTWORDS):
            rows = []
            for case, pcm in zip(cases, clips, strict=True):
                samples = np.frombuffer(pcm, dtype="<i2").astype(np.float32) / np.float32(32768)
                t0 = time.perf_counter()
                segments, _ = model.transcribe(samples, language=language, hotwords=words,
                                                vad_filter=True, condition_on_previous_text=False)
                text = "".join(seg.text for seg in segments)
                asr_ms = round((time.perf_counter() - t0) * 1000)
                row = await evaluate(case, agent, [text])
                print(f"{row.label} ASR={asr_ms} ms")
                rows.append(row)
            label = f"{language or 'auto'}/{'hotwords' if words else 'plain'}/{mode}"
            passed &= report(label, rows)
    return int(not passed)


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
