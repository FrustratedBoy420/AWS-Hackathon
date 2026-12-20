# Phase 3 readiness: T14 smoke test and T15 usability check

Sachi, 20 Dec 2026, updated 14:00 IST. Statuses come from `main` `062376f` (`TEAM.md`, `MEMORY.md`, `questions.md`) and from this session. **No Phase 3 testing has been done on the demo laptop.** Refresh this table at each check-in.

## 1. Where things stand

| Item | Status | Evidence |
|---|---|---|
| Approvals (D1–D3, A1–A6) | **Given** (relayed by Sachi, 20 Dec) | `docs/qa/questions-for-mridul.md` |
| P1 question fix, P2, P3 | **Applied on `sachi/my-tasks`**, uncommitted; not on `main` yet | 280 tests pass on the merged branch |
| Branch | Merged level with `main` `062376f` (local, not pushed) | `docs/sachi/phase-2-report.md` § 2 |
| **Machine used in this session** | **Not the demo laptop.** HP ProBook 440 G6, i5-8265U, 16 GB, Intel UHD 620, no model files | Read from Windows on 20 Dec |
| Official demo laptop | HP Victus, i5-12450H, 16 GB, RTX 2050 (D-023) | Not reachable from this session |

## 2. Dependency tracker

| Dependency | Owner | Needed for | Status | Ready when | Evidence to check |
|---|---|---|---|---|---|
| **Demo laptop access** | Mridul | T14, T15 | Not available to Sachi's session | Sachi or Claude has a session on the HP Victus | — |
| **P1 on `main`** | Sachi (PR), Mridul (merge) | T14 on the demo build | Applied locally only | PR merged; demo laptop pulls `main` | PR link |
| **T12** 12 consented clips | Mridul | T14 pass B | **todo.** Not recorded; never to be made up or synthesized | `01`–`12` in `data/clips/` on the HP Victus, one consented speaker | `prepare_clips.py` prints `12 of 12 prepared` |
| **Speech model startup** | Claude / Mridul | T14 pass B, live mic, T15 | **Passed on the demo laptop on `cbbfb3c`, recorded by Claude** (`questions.md` Q7): `install.py --check-assets` 8/8; launcher `"correction": "agent"`, speech `pinned`; warm-up Whisper 5.8 s, Qwen 8.1 s, VAD 2 ms; 70 s wall time. **Not rechecked by Sachi** | Rerun `scripts.launch --mode full --check` on the commit that includes P1, and paste the output | Launcher output |
| **Local LLM** (Qwen3.5-4B, llama.cpp b13368) | Claude | T14 with Strands | Passed in the same Q7 run (agent median about 4.2 s per turn with Chrome open) | Same launcher check | Launcher output |
| **T10** seven-line mic run | Claude + Varun (Mridul speaks) | T14 live part, T15 | **Not done** (`questions.md` Q12: answer pending) | 7 lines pass on the mic on the demo laptop | `TEAM.md` row says done |
| **T28** rehearse 3 times, log timings | Mridul + Claude | T14 (copied, not rerun) | **Not done** | 3 runs logged with timings and failures | `MEMORY.md` log |
| **T27** warm-up and timings | Claude | T14 timings | **Not done** | Warm-up in `WORKFLOWS.md` § 5; timings in `MEMORY.md` | `MEMORY.md` |
| **Mridul's sample recipe** with voice clips | Mridul | T15 Part 2 | Not made | Saved in the app on the demo laptop | Visible in the recipe list |
| **T15 participant** | Sachi | T15 | Not recruited | Someone who has never seen Miraaz agrees, with verbal consent (script § 2) | Notes sheet, no name |
| **Native-reader check** | A native Hindi reader, asked by Sachi | T15 in Hindi; T11 | Not asked yet | `hindi-review-sheet.md` filled in; mock changes listed | Log in `docs/qa/native-review-request.md` |

**Earliest start.**
- **T14 pass A (text):** as soon as someone is at the demo laptop. Ideally after the P1 PR lands; otherwise record F12 as a known issue.
- **Pass B (audio):** waits for T12. It stays pending until real consented clips exist.
- **T15:** waits for T10, the sample recipe and a participant. In Hindi, it also waits for the native-reader check; in English, it does not.

## 3. Preview on Sachi's laptop (not a T14 result)

The same commands ran on the merged branch with P1, on the ProBook. **This is not the official run and does not count toward T14.**

| Run | Result |
|---|---|
| `pytest -q` / `ruff check .` / `mypy server` | 280 passed / clean / clean |
| `pytest -q tests/test_halwa.py tests/test_delivery.py` | 18 passed |
| `python -m scripts.evaluate` (text, rules only) | 23 cases: 21 correct, 2 clarified, 0 wrong writes |
| `--agent-port 8787` | Not run: no llama-server or model on this laptop |

## 4. T14 run-day checklist

Full plan: `docs/qa/smoke-test-plan.md`.

- [ ] On the HP Victus: `main` pulled (with P1); venv up to date (`pip install -r requirements-dev.txt`)
- [ ] Gates: `pytest -q`, `ruff check .`, `mypy server`, `pytest -q tests/test_halwa.py tests/test_delivery.py`
- [ ] `python -m scripts.launch --mode full --check` → `"correction": "agent"`; output pasted (this is the speech-model startup evidence)
- [ ] Chrome and heavy apps closed; free RAM noted
- [ ] Pass A: `python -m scripts.evaluate`, then with `--agent-port 8787`; summary lines pasted
- [ ] Clips (after T12): `python docs/qa/prepare_clips.py data/clips data/eval-clips` → `12 of 12 prepared`
- [ ] Pass B: `python -m scripts.evaluate --clips data/eval-clips` (rules, then `--agent-port 8787`)
- [ ] Failures checked in **Import a recording**; no transcripts in git
- [ ] T28 logs copied; T27 timings referenced, only if they exist
- [ ] Report filled (smoke plan § 7); core silent wrong updates counted; go or no-go stated
- [ ] Results handed to Mridul or Claude for `MEMORY.md`; bugs filed for T16

## 5. Audio readiness checklist

- [ ] Each clip is one consented speaker saying one `cases.json` smoke line; clip 12 has kitchen noise
- [ ] Files named by case number (`01`…`12`), kept unchanged in `data/clips/` (git-ignored)
- [ ] Copies made with `prepare_clips.py`. Tested on synthetic tones only: all 12 accepted by `read_clip`, originals untouched. Synthetic tones are not clips and are never used as T12
- [ ] Whisper check passes in the launcher
- [ ] No audio, transcripts or `data/` files staged in git

## 6. T15 run-day checklist

Full script: `docs/qa/usability-script.md`.

- [x] Mridul's go-ahead
- [ ] Participant has never seen Miraaz; verbal consent recorded on the notes sheet (no name)
- [ ] Hindi lines reviewed, if the session is in Hindi
- [ ] T10 mic run passed; app warm; live mic tested; Mridul's sample recipe visible
- [ ] Script card and `usability-notes.md` ready; timer
- [ ] After: Part 1 recipe deleted; notes filled; top 3 issues posted for T16

## 7. What "done" will mean

| Task | Done when (`TEAM.md`) | Not done until |
|---|---|---|
| T14 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path | Both passes run on the demo laptop and reported with denominators |
| T15 | Notes on where they hesitated | One real session run with consent and the notes filled |
