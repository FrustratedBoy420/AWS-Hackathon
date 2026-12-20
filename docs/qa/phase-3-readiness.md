# Phase 3 readiness: T14 smoke test and T15 usability check

Sachi, 20 Dec 2026, 12:30 IST. Statuses are taken from `main` `cbbfb3c` (`TEAM.md`, `MEMORY.md`, `questions.md`). **No Phase 3 testing has been done.** Refresh this table at each check-in.

## 1. Dependency tracker

| Dependency | Owner | Needed for | Status on `main` | Ready when | Evidence to check |
|---|---|---|---|---|---|
| **T12** 12 consented clips | Mridul | T14 pass B | **todo** | `01`–`12` (any audio format) in `data/clips/` on the HP Victus, one speaker, originals unchanged; list in `MEMORY.md` | `prepare_clips.py` prints `12 of 12 prepared` |
| **Speech model** (Whisper small) | Claude / Mridul | T14 pass B, live mic | **Files present and verified on the demo laptop** (revision `536b066`, `questions.md` Q1) | `scripts.launch --mode full --check` passes on current `main` | Launcher output |
| **Local LLM** (Qwen3.5-4B, llama.cpp b13368) | Claude | T14 with Strands | Files verified on the demo laptop; laptop Strands trial approved (Q7). Laptop result not yet in `MEMORY.md` | llama-server on 127.0.0.1:8787; launcher reports `"correction": "agent"` | Launcher output; `MEMORY.md` |
| **T10** live path, seven-line mic run | Claude + Varun | T14 live part, T15 | **review** (PR #11, #12): "seven-line mic run not yet done" | 7-line script passes on the mic on the demo laptop | `TEAM.md` row says done |
| **T28** rehearse 3 times, log timings | Mridul + Claude | T14 (copied, not rerun) | **todo** | 3 runs logged with stage timings and failures | `MEMORY.md` log |
| **T27** warm-up and timings | Claude | T14 timings | **todo** | Warm-up in `WORKFLOWS.md` § 5; timings in `MEMORY.md` | `MEMORY.md` |
| **P1** question fix | Claude / Codex (after Mridul's OK) | Fewer avoidable failures; not a hard blocker | Proposed, verified (`proposed-fixes.md`) | Merged on `main` | PR merged |
| **Mridul's go-ahead for T15** | Mridul | T15 | Not given | Script and data plan OK; participant agreed (Q-3) | Message in the team chat |
| **Mridul's sample recipe** with voice clips | Mridul | T15 Part 2 | Not made | Saved in the app on the demo laptop | Visible in the recipe list |
| **Native-reader check** of the Hindi script | A native Hindi reader | T15 in Hindi | Not done | `hindi-review-sheet.md` filled in | Sheet signed with initials |
| **Branch** | Sachi | Merging Sachi's docs | `sachi/my-tasks` is behind `main` (`fd45eb1` vs `cbbfb3c`) | Branch updated or a fresh PR from `main`, with Sachi's approval | — |

**Earliest start.**
- **T14 pass A (text)** needs only current `main` on the demo laptop. It can run as soon as Mridul says go; it does not wait for the clips.
- **Pass B (audio)** waits for T12.
- **T15** waits for T10, Mridul's go-ahead and the sample recipe.

## 2. T14 run-day checklist

Full plan: `docs/qa/smoke-test-plan.md`.

- [ ] On the HP Victus: `main` pulled; venv up to date (`pip install -r requirements-dev.txt`)
- [ ] Gates: `pytest -q`, `ruff check .`, `mypy server`, `pytest -q tests/test_halwa.py tests/test_delivery.py`
- [ ] `python -m scripts.launch --mode full --check` → `"correction": "agent"`
- [ ] Chrome and heavy apps closed; free RAM noted
- [ ] Pass A: `python -m scripts.evaluate` and `--agent-port 8787`; summary lines pasted
- [ ] Clips: `python docs/qa/prepare_clips.py data/clips data/eval-clips` → `12 of 12 prepared`
- [ ] Pass B: `python -m scripts.evaluate --clips data/eval-clips` (rules, then `--agent-port 8787`)
- [ ] Failures checked in **Import a recording** (recognition or reasoning); no transcripts in git
- [ ] T28 logs copied; T27 timings referenced
- [ ] Report filled (smoke plan § 7); core silent wrong updates counted; go or no-go stated
- [ ] Results handed to Mridul or Claude for `MEMORY.md`; bugs filed for T16

## 3. Audio readiness checklist

- [ ] Each clip is one consented speaker saying one `cases.json` smoke line; clip 12 has kitchen noise
- [ ] Files named by case number (`01`…`12`), kept unchanged in `data/clips/` (git-ignored)
- [ ] Copies made with `prepare_clips.py`. Tested on synthetic tones (WAV 8–48 kHz, mono and stereo, FLAC): all 12 accepted by `scripts.evaluate.read_clip`; originals untouched
- [ ] Whisper check passes in the launcher
- [ ] No audio, transcripts or `data/` files staged in git

## 4. T15 run-day checklist

Full script: `docs/qa/usability-script.md`.

- [ ] Mridul's go-ahead; participant has never seen Miraaz; verbal consent
- [ ] Hindi lines reviewed (if the session is in Hindi)
- [ ] App warm; live mic tested; Mridul's sample recipe visible
- [ ] Script card and `usability-notes.md` ready; timer
- [ ] After: Part 1 recipe deleted; notes filled; top 3 issues posted for T16

## 5. What "done" will mean

| Task | Done when (`TEAM.md`) | Not done until |
|---|---|---|
| T14 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path | Both passes run on the demo laptop and reported with denominators |
| T15 | Notes on where they hesitated | One real session run with consent and the notes filled |
