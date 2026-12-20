# T14 gate report (template)

Owner: Sachi (T14). Prepared 20 Dec 2026. **Empty template: nothing here has been run on the demo laptop.** Fill it in on the HP Victus (D-023) on the commit being demoed. Paste real output only; leave a row empty, with the reason, if it was not run. A row that was not run never counts as a pass.

The gates are the ones in `AGENTS.md` § Gates, plus the model and machine checks from `docs/qa/smoke-test-plan.md` § 1 (B5–B7).

## 1. Run details

```
Date and time (IST):            Run by:                 Watched by:
Machine: HP Victus, i5-12450H, 16 GB, RTX 2050 (D-023)   Windows build:
Commit (git rev-parse --short HEAD):          Branch: main      PR #21 merged: yes / no
Python (python --version):                   venv rebuilt from requirements-dev.txt: yes / no
Free RAM before the run (Task Manager):      Chrome and heavy apps closed: yes / no
Network: on / off (T27 network-off check)
```

## 2. Gates

Run from the repository root in PowerShell, with `.\.venv\Scripts\Activate.ps1` first.

| # | Gate (`AGENTS.md`) | Command | Rule | Result | Output pasted (§ 4) |
|---|---|---|---|---|---|
| G1 | Unit and fixture tests | `python -m pytest -q` | All pass; no fixture's expected state edited | __ passed / __ failed | ☐ |
| G2 | Lint | `ruff check .` | Clean | clean / __ errors | ☐ |
| G3 | Types | `mypy server` | Clean on `server/` | clean / __ errors | ☐ |
| G4 | Demo-path tests | `python -m pytest -q tests/test_halwa.py tests/test_delivery.py` | All pass | __ passed | ☐ |
| G5 | Secrets | `python docs/qa/repo_scan.py` (tracked files and history) plus `ruff check .` (S rules) | Nothing flagged, or each item explained | flagged __ | ☐ |
| G6 | Security (OWASP basics) | `scripts.launch` output shows `127.0.0.1`; `git grep -n "eval(" -- server web` | Loopback only; no `eval` | ☐ loopback ☐ no eval | ☐ |
| G7 | Accessibility (manual, real app) | Tab through Home, consent, recording, question, recipe; check focus, 44 px targets, state in text | All three hold | pass / issues: __ | notes |
| G8 | Demo path, live | The seven-line script on the mic (T10, T28) | Ghee 2 → 2½, carrots untouched, cue attached, reopen works, 0 silent wrong updates | pass / fail / **not run** | T28 log |

**G8 depends on T10 and T28.** If the live seven-line run has not happened, write **not run**; G8 is not a pass.

## 3. Models and startup (B5, B6)

| # | Check | Command or source | Expected | Result |
|---|---|---|---|---|
| M1 | Assets offline | `py -3.13 deploy/install.py --check-assets` | 8/8 OK | |
| M2 | Startup trial | `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` | `"correction": "agent"`, 3 steps, 3 PDFs, speech `pinned` | |
| M3 | Warm-up timings | from M2 output | Whisper __ s, Qwen agent __ s, VAD __ ms, wall __ s | |
| M4 | Versions | `MEMORY.md`, M1 output | Whisper small `536b066`; Qwen3.5-4B Q4_K_M (digest from M1); llama.cpp b13368 | |

M2 is the **speech-model startup evidence** for this commit. The earlier pass on `cbbfb3c` (`questions.md` Q7, by Claude) does not count for a newer commit.

## 4. Output

Paste each command's last lines (the summary) here. **No transcripts, recordings or personal data.**

```
G1 pytest:
G2 ruff:
G3 mypy:
G4 demo-path tests:
G5 repo_scan RESULT line:
M1 check-assets:
M2 launcher JSON summary:
```

## 5. Result

```
Gates passed: __ of 8 (rows not run: __, reason: ______)
Startup check (M2): pass / fail
Blocking failures (go to T16 with the bug template, smoke plan § 8): ______
Handed to: Mridul / Claude for MEMORY.md        Time:
```

**Reference only, not T14 evidence.** On Sachi's ProBook, on PR #21's head `a95c484`: G1 280 passed; G2 clean; G3 clean; G4 18 passed; G5 nothing flagged (full history and PR range). The ProBook has no models, so M1–M3 were not run there.
