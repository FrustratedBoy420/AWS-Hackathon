# T14 smoke results (draft to fill in)

Owner: Sachi (T14). Prepared 20 Dec 2026. **No results yet: every value below is blank until the run on the demo laptop.** This file replaces the report template that used to be in `docs/qa/smoke-test-plan.md` § 7. When it is filled in, § 6 is the text Mridul or Claude copies into `MEMORY.md` (Sachi does not edit `MEMORY.md`).

**Rules.**
- Numbers come only from runs on the HP Victus (D-023), on the commit in `docs/qa/gate-report.md`.
- Text (pass A) and audio (pass B) are always kept apart.
- A case that was not run is listed with its reason and never counts as a pass.
- No transcripts, recordings or personal data go in this file.

## 1. How to fill it in

Logs go in `data/t14/`, which is git-ignored, so the logs stay on the laptop.

```powershell
New-Item -ItemType Directory -Force data\t14
python -m scripts.evaluate > data\t14\text-rules.txt
python -m scripts.evaluate --agent-port 8787 > data\t14\text-strands.txt
# after T12, with the clips prepared (smoke plan § 2):
python -m scripts.evaluate --clips data\eval-clips > data\t14\clips-rules.txt
python -m scripts.evaluate --clips data\eval-clips --agent-port 8787 > data\t14\clips-strands.txt
python docs/qa/summarize_eval.py data\t14\text-rules.txt data\t14\text-strands.txt data\t14\clips-rules.txt data\t14\clips-strands.txt
```

`summarize_eval.py` prints the tables below, already filled in. It reads only the tool's own result lines and never echoes any other line. Paste its output over §§ 2–4, then add the recognition-or-reasoning column by opening each failed clip in **Import a recording**. Each `scripts.evaluate` run exits nonzero if any case is missed, invalid or a wrong write; that is expected and does not stop the next command.

## 2. Pass A (text)

| Mode | n | correct | clarified | missed | wrong_write | invalid | first (ms) | warm median (ms) | p95 / max (ms) |
|---|---|---|---|---|---|---|---|---|---|
| rules | __ / 23 | | | | | | | | |
| strands | __ / 23 | | | | | | | | |

## 3. Pass B (audio): waits for the T12 clips

| Setting | Mode | correct | clarified | missed | wrong_write | invalid | Case 12 | ASR median (ms) | warm median (ms) |
|---|---|---|---|---|---|---|---|---|---|
| auto / plain | rules | __ / 12 | | | | | | | |
| auto / hotwords | rules | __ / 12 | | | | | | | |
| hi / plain | rules | __ / 12 | | | | | | | |
| hi / hotwords | rules | __ / 12 | | | | | | | |
| auto / plain | strands | __ / 12 | | | | | | | |
| auto / hotwords | strands | __ / 12 | | | | | | | |
| hi / plain | strands | __ / 12 | | | | | | | |
| hi / hotwords | strands | __ / 12 | | | | | | | |

If the clips are not recorded by the run, write **"Pass B not run: T12 clips not available"** here. Do not use synthetic or text-to-speech audio instead.

## 4. Failures

Core cases are smoke 01, 02, 03, 05, 12 and control 3 (smoke plan § 5).

| Case | Pass and setting | Outcome | Recognition or reasoning | Core? | Bug filed |
|---|---|---|---|---|---|
| | | | | | |

One bug per failure, using the bug template (smoke plan § 8). Send ASR and agent bugs to Varun, and reducer, cue and UI bugs to Claude (T16).

## 5. Live and timing (copied, not rerun)

| Item | Source | Value |
|---|---|---|
| Seven-line mic run (G8) | T10, T28 log in `MEMORY.md` | pass / fail / **not run** |
| Speech end to visible update | T27 timings in `MEMORY.md` | __ s (target 3 s) / **not measured** |
| Agent time per turn | M2 or T28 | median __ s |

## 6. Text for `MEMORY.md` (Mridul or Claude pastes it)

```
## T14 smoke results (<date>, HP Victus, commit <hash>)
Gates: pytest <n> passed; ruff clean; mypy clean; demo-path tests <n> passed; startup check <pass/fail>.
Pass A text, rules: <correct>/23 correct, <clarified> clarified, <missed> missed, <wrong> wrong writes, <invalid> invalid.
Pass A text, strands: <...>/23 ...
Pass B audio (12 consented clips, one speaker): <best setting> <correct>/12 ...; <or "not run: T12 clips not available">
Silent wrong updates on core cases: <n> (0 required). Verdict: GO / NO-GO.
Not run: <list with reasons>.
Bugs filed for T16: <links>.
```

## 7. Verdict

```
Silent wrong updates on core cases: __ (0 required)
Go / no-go: ____        Decided by: Sachi, told to Mridul at: ____
Cases not run, with the reason: ______
```
