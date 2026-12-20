"""Turn saved `python -m scripts.evaluate` output into the T14 report tables (Markdown).

Usage, on the demo laptop, from the repository root:
    python -m scripts.evaluate > data/t14/text-rules.txt
    python -m scripts.evaluate --agent-port 8787 > data/t14/text-strands.txt
    python docs/qa/summarize_eval.py data/t14/text-rules.txt data/t14/text-strands.txt

Only lines in the tool's own formats are read: case results, summary lines and ASR timings.
Any other line is counted and never printed, so nothing else from the log (errors, paths,
speech) can reach the report. The verdict line counts silent wrong updates on the core cases
in docs/qa/smoke-test-plan.md section 5; the go or no-go call itself stays with the tester.
"""

from __future__ import annotations

import argparse
import re
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

OUTCOMES = ("correct", "clarified", "missed", "wrong_write", "invalid")
CORE = {"smoke-01", "smoke-02", "smoke-03", "smoke-05", "smoke-12", "control-3"}
EXPECTED_N = {"text": 23, "clips": 12}
MODE = r"(?P<mode>[a-z]+/[a-z]+(?:/[a-z]+)?)"
CASE = re.compile(
    "^" + MODE + r" (?P<case>smoke-\d{2}|control-\d|pitfall-\d) "
    r"(?P<outcome>correct|clarified|missed|wrong_write|invalid) (?P<ms>\d+) ms$"
)
SUMMARY = re.compile(
    "^" + MODE + r" n=(?P<n>\d+) \{[^}]*\} first=(?P<first>[\d.]+) ms "
    r"warm median=(?P<median>[\d.]+) ms p95=(?P<p95>[\d.]+) ms max=(?P<max>[\d.]+) ms$"
)
ASR = re.compile(r"^(?P<case>smoke-\d{2}) ASR=(?P<ms>\d+) ms$")


Rows = dict[str, list[tuple[str, str, int]]]
Summaries = dict[str, dict[str, str]]


def parse(lines: list[str]) -> tuple[Rows, Summaries, dict[str, list[int]], int]:
    cases: Rows = defaultdict(list)
    summaries: dict[str, dict[str, str]] = {}
    asr: dict[str, list[int]] = defaultdict(list)
    pending_asr: list[int] = []
    ignored = 0
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        if m := ASR.match(line):
            pending_asr.append(int(m["ms"]))
        elif m := CASE.match(line):
            cases[m["mode"]].append((m["case"], m["outcome"], int(m["ms"])))
        elif m := SUMMARY.match(line):
            summaries[m["mode"]] = m.groupdict()
            if pending_asr:
                asr[m["mode"]] = pending_asr
                pending_asr = []
        else:
            ignored += 1
    return cases, summaries, asr, ignored


def kind(mode: str) -> str:
    return "text" if mode.startswith("text/") else "clips"


def render(cases: Rows, summaries: Summaries, asr: dict[str, list[int]], ignored: int) -> str:
    out: list[str] = []
    text_modes = [m for m in cases if kind(m) == "text"]
    clip_modes = [m for m in cases if kind(m) == "clips"]
    if text_modes:
        out += ["**Pass A (text)**", "",
                "| Mode | n | correct | clarified | missed | wrong_write | invalid | first (ms) "
                "| warm median (ms) | p95 / max (ms) |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for m in text_modes:
            c = Counter(o for _, o, _ in cases[m])
            s = summaries.get(m, {})
            counts = " | ".join(str(c[o]) for o in OUTCOMES)
            timing = f"{s.get('first', '?')} | {s.get('median', '?')} | "
            timing += f"{s.get('p95', '?')} / {s.get('max', '?')}"
            out.append(f"| {m.split('/', 1)[1]} | {len(cases[m])} / {EXPECTED_N['text']} | "
                       f"{counts} | {timing} |")
        out.append("")
    if clip_modes:
        out += ["**Pass B (audio)**", "",
                "| Setting | Mode | correct | clarified | missed | wrong_write | invalid | Case 12 "
                "| ASR median (ms) | warm median (ms) |",
                "|---|---|---|---|---|---|---|---|---|---|"]
        for m in clip_modes:
            language, words, mode = m.split("/")
            c = Counter(o for _, o, _ in cases[m])
            n = len(cases[m])
            case12 = next((o for k, o, _ in cases[m] if k == "smoke-12"), "not run")
            a = asr.get(m)
            asr_med = f"{statistics.median(a):.0f}" if a else "?"
            warm = summaries.get(m, {}).get("median", "?")
            out.append(f"| {language} / {words} | {mode} | {c['correct']} / {n} | "
                       f"{c['clarified']} | {c['missed']} | {c['wrong_write']} | {c['invalid']} | "
                       f"{case12} | {asr_med} | {warm} |")
        out.append("")
    fails = [(m, k, o) for m in cases for k, o, _ in cases[m] if o not in ("correct", "clarified")]
    out += ["**Failures**", "",
            "| Case | Pass and setting | Outcome | Recognition or reasoning | Core? | Bug filed |",
            "|---|---|---|---|---|---|"]
    rows = [f"| {k} | {m} | {o} | ____ | {'**yes**' if k in CORE else 'no'} | ____ |"
            for m, k, o in fails]
    out += rows or ["| (none) | | | | | |"]
    out.append("")
    short = [f"{m}: {len(cases[m])} of {EXPECTED_N[kind(m)]}"
             for m in cases if len(cases[m]) != EXPECTED_N[kind(m)]]
    core_wrong = sorted({(m, k) for m, k, o in fails if o == "wrong_write" and k in CORE})
    verdict = f"**Silent wrong updates on core cases: {len(core_wrong)}** (0 required)"
    if core_wrong:
        verdict += " -> **NO-GO**: " + ", ".join(f"{k} ({m})" for m, k in core_wrong)
    out.append(verdict)
    if short:
        out.append("**Incomplete runs (cases not run never count as passes):** " + "; ".join(short))
    out.append(f"Lines not in the tool's formats (counted, not shown): {ignored}")
    return "\n".join(out) + "\n"


def read_log(path: Path) -> str:
    """Windows PowerShell 5.1 writes `>` redirects as UTF-16; other shells write UTF-8."""
    data = path.read_bytes()
    if data[:2] in (b"\xff\xfe", b"\xfe\xff"):
        return data.decode("utf-16", errors="replace")
    return data.decode("utf-8-sig", errors="replace")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("logs", nargs="+", type=Path, help="saved scripts.evaluate output files")
    args = ap.parse_args()
    lines: list[str] = []
    for p in args.logs:
        if not p.is_file():
            ap.error(f"not a file: {p.name}")
        lines += read_log(p).splitlines()
    cases, summaries, asr, ignored = parse(lines)
    if not cases:
        print("No scripts.evaluate result lines found.", file=sys.stderr)
        return 1
    sys.stdout.write(render(cases, summaries, asr, ignored))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
