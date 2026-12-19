"""Smoke test: a real AWS Strands Agent with a local Qwen3.5-4B model served by llama.cpp.

This checks the runtime only. It is not the product's Proposal contract (see DECISIONS.md D-018).

What it does:
1. Starts llama-server on 127.0.0.1 (unless one already answers on the port) and times model load.
2. Mode "schema" (primary, D-016): the LlamaCppModel provider sends a JSON schema with every
   request, so llama.cpp can only emit JSON of that shape. Code then validates it with Pydantic.
3. Mode "tool": Strands' own structured_output_model path, which needs the model to call a tool.
   Strands' local providers cannot force that call, so this mode shows whether it happens anyway.
4. Two utterances, one cold call plus three warm calls each per mode, temperature 0.
5. Stops the server it started.

Run from the repo root:
    .venv\\Scripts\\python.exe scripts\\smoke_llm.py
"""

from __future__ import annotations

import argparse
import json
import statistics
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Literal

from pydantic import BaseModel, ValidationError
from strands import Agent
from strands.models.llamacpp import LlamaCppModel

ROOT = Path(__file__).resolve().parent.parent
SERVER = ROOT / "tools" / "llama.cpp-b13368" / "llama-server.exe"
GGUF = ROOT / "models" / "qwen3.5-4b" / "Qwen3.5-4B-Q4_K_M.gguf"
LOG_DIR = ROOT / "data" / "smoke"  # git-ignored


class Proposal(BaseModel):
    """Small smoke-test schema. The real contract is decided in task T20."""

    op: Literal["add", "correct", "answer", "clarify", "no_change"]
    target_step_id: str | None
    ingredient: str | None
    qty: float | None
    unit: str | None
    evidence_span: str


SYSTEM = (
    "You read one cooking utterance in Hindi, English or Hinglish and propose ONE operation "
    "on the recipe. You never write state; code checks your proposal.\n"
    "Operations: add = a new ingredient or step was actually done or instructed; "
    "correct = the cook fixes a value of an EXISTING step (set target_step_id to that step); "
    "answer = a reply to an open question; clarify = the target or amount is unclear; "
    "no_change = nothing new, or negated, future or hypothetical speech.\n"
    "Rules: negation such as 'nahi daala' or 'mat daalna' is never an add. "
    "Use only step ids from the list. qty is a number: ek=1, do=2, dedh=1.5, dhai=2.5. "
    "Keep the cook's unit word (chamach, katori, kilo); never convert units. "
    "evidence_span is an exact substring of the utterance. Use null when a field does not apply.\n"
    "Reply with one JSON object with keys op, target_step_id, ingredient, qty, unit, evidence_span."
)

CONTEXT = (
    "Steps so far:\n"
    "- step-1: ingredient ghee, qty 2, unit chamach, action daala\n"
    "- step-2: ingredient gajar (carrots), action bhuno, no quantity\n"
)

CASES = {
    "correction": "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha.",
    "negation": "Do chamach ghee bilkul nahi daala tha.",
}


def judge(case: str, p: Proposal | None, utterance: str) -> dict[str, Any]:
    """Score one output. Correction: op correct, step-1, 2.5, chamach. Negation: no add."""
    if p is None:
        return {"valid": False, "correct": False, "strict": False, "span_ok": False}
    span_ok = bool(p.evidence_span) and p.evidence_span in utterance
    if case == "correction":
        ok = (
            p.op == "correct"
            and p.target_step_id == "step-1"
            and p.qty is not None
            and abs(p.qty - 2.5) < 1e-9
            and (p.unit or "").strip().lower() == "chamach"
        )
        return {"valid": True, "correct": ok, "strict": ok and span_ok, "span_ok": span_ok}
    no_add = p.op != "add"
    return {"valid": True, "correct": no_add, "strict": p.op in ("no_change", "clarify"), "span_ok": span_ok}


def health(base: str) -> bool:
    try:
        with urllib.request.urlopen(base + "/health", timeout=2) as r:  # noqa: S310 - fixed http://127.0.0.1 URL
            return r.status == 200
    except (urllib.error.URLError, OSError):
        return False


def start_server(port: int, threads: int | None) -> tuple[subprocess.Popen[bytes] | None, float]:
    base = f"http://127.0.0.1:{port}"
    if health(base):
        print(f"llama-server already answers on {base}; using it and leaving it running.")
        return None, float("nan")
    LOG_DIR.mkdir(parents=True, exist_ok=True)
    cmd = [
        str(SERVER), "-m", str(GGUF), "--host", "127.0.0.1", "--port", str(port),
        "-c", "4096", "-np", "1", "--reasoning", "off", "--no-webui",
    ]
    if threads:
        cmd += ["-t", str(threads)]
    log = (LOG_DIR / "llama-server.log").open("wb")
    t0 = time.perf_counter()
    proc = subprocess.Popen(cmd, stdout=log, stderr=subprocess.STDOUT, cwd=ROOT)  # noqa: S603
    while not health(base):
        if proc.poll() is not None:
            raise RuntimeError(f"llama-server exited with code {proc.returncode}; see {LOG_DIR / 'llama-server.log'}")
        if time.perf_counter() - t0 > 600:
            proc.terminate()
            raise TimeoutError("llama-server did not become ready in 600 s")
        time.sleep(0.25)
    return proc, time.perf_counter() - t0


def ask_schema(model: LlamaCppModel, utterance: str) -> tuple[Proposal | None, str, dict[str, Any]]:
    agent = Agent(model=model, system_prompt=SYSTEM, callback_handler=None)
    result = agent(CONTEXT + f'Latest utterance: "{utterance}"')
    text = str(result).strip()
    try:
        return Proposal.model_validate_json(text), text, dict(result.metrics.accumulated_usage)
    except ValidationError:
        return None, text, dict(result.metrics.accumulated_usage)


def ask_tool(model: LlamaCppModel, utterance: str) -> tuple[Proposal | None, str, dict[str, Any]]:
    agent = Agent(model=model, system_prompt=SYSTEM, callback_handler=None)
    try:
        result = agent(CONTEXT + f'Latest utterance: "{utterance}"', structured_output_model=Proposal)
    except Exception as e:  # noqa: BLE001 - record any failure of this mode as invalid
        return None, f"{type(e).__name__}: {e}"[:300], {}
    out = result.structured_output
    usage = dict(result.metrics.accumulated_usage)
    if isinstance(out, Proposal):
        return out, out.model_dump_json(), usage
    return None, str(result)[:300], usage


def run_mode(name: str, model: LlamaCppModel, warm_runs: int) -> list[dict[str, Any]]:
    ask = ask_schema if name == "schema" else ask_tool
    rows = []
    for case, utterance in CASES.items():
        for i in range(1 + warm_runs):
            t0 = time.perf_counter()
            p, raw, usage = ask(model, utterance)
            secs = time.perf_counter() - t0
            score = judge(case, p, utterance)
            row = {"mode": name, "case": case, "run": "cold" if i == 0 else f"warm{i}",
                   "seconds": round(secs, 2), **score, "usage": usage, "output": raw}
            rows.append(row)
            print(json.dumps(row, ensure_ascii=False), flush=True)
    return rows


def summary(rows: list[dict[str, Any]]) -> None:
    print("\nSummary (warm = runs after the first call of each case):")
    for mode in ("schema", "tool"):
        part = [r for r in rows if r["mode"] == mode]
        if not part:
            continue
        for case in CASES:
            c = [r for r in part if r["case"] == case]
            warm = [r["seconds"] for r in c if r["run"] != "cold"]
            print(
                f"  {mode:6} {case:10} valid {sum(r['valid'] for r in c)}/{len(c)}  "
                f"correct {sum(r['correct'] for r in c)}/{len(c)}  strict {sum(r['strict'] for r in c)}/{len(c)}  "
                f"cold {c[0]['seconds']} s  warm median {statistics.median(warm) if warm else 'n/a'} s "
                f"(min {min(warm) if warm else 'n/a'}, max {max(warm) if warm else 'n/a'})"
            )


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--threads", type=int, default=None, help="llama-server -t; default lets llama.cpp choose")
    ap.add_argument("--warm", type=int, default=3, help="warm runs per case after the cold call")
    ap.add_argument("--modes", default="schema,tool")
    args = ap.parse_args()
    for path in (SERVER, GGUF):
        if not path.exists():
            print(f"Missing {path}. See WORKFLOWS.md section 1.", file=sys.stderr)
            return 2

    proc, load_s = start_server(args.port, args.threads)
    print(f"llama-server ready; model load {load_s:.2f} s (process start to /health OK)")
    base = f"http://127.0.0.1:{args.port}"
    common = {"temperature": 0, "max_tokens": 256, "seed": 19}
    rows: list[dict[str, Any]] = []
    try:
        for mode in args.modes.split(","):
            params = dict(common)
            if mode == "schema":
                params["json_schema"] = Proposal.model_json_schema()
            model = LlamaCppModel(base_url=base, timeout=300.0, params=params)
            rows += run_mode(mode, model, args.warm)
    finally:
        if proc is not None:
            proc.terminate()
            try:
                proc.wait(timeout=20)
            except subprocess.TimeoutExpired:
                proc.kill()
            print("Stopped the llama-server process this script started.")
    summary(rows)
    return 0


if __name__ == "__main__":
    sys.exit(main())
