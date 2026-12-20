# Phase 3 readiness: T14, T15 and T18

Sachi, 20 Dec 2026, Phase 3 preparation update. Statuses come from `main` `062376f` (`TEAM.md`, `MEMORY.md`, `questions.md`), PR #21 and this session.

**Status.**
- **Nothing in Phase 3 has been run on the demo laptop.**
- No clips exist.
- No T15 participant has been asked.
- Everything Sachi can prepare alone is ready (§ 2).

## 1. Where things stand

| Item | Status | Evidence |
|---|---|---|
| PR #21 (P1 fix, P2, P3, D3, docs) | **Open, mergeable, no reviews yet** | GitHub |
| Phase 3 prep files | Ready, uncommitted on `sachi/my-tasks` | § 2 |
| Machine used in this session | **Not the demo laptop:** HP ProBook 440 G6 (i5-8265U, Intel UHD 620, no model files) | Read from Windows |
| Official demo laptop | HP Victus, i5-12450H, 16 GB, RTX 2050 (D-023) | Not reachable from this session |

## 2. Ready to run (prepared and tested here)

| Task | What is ready | Tested how |
|---|---|---|
| T14 gates | `docs/qa/gate-report.md`: G1–G8 from `AGENTS.md`, models and startup (M1–M4), paste blocks | Commands run on the ProBook (reference only): 280 passed, ruff and mypy clean, repo scan clean, `eval(` and `0.0.0.0` searches empty |
| T14 results | `docs/qa/t14-results-draft.md`: commands that save logs to `data/t14/`, tables, failures, verdict, and the text for `MEMORY.md` | — |
| T14 summary | `docs/qa/summarize_eval.py`: turns saved logs into the tables; counts core silent wrong updates; never echoes other lines; reads UTF-16 (PowerShell `>`) and UTF-8 | Real text log (23 / 23, 21 correct); a synthetic format test with invented values, which printed none of its junk lines and flagged the core wrong write as NO-GO; error paths; ruff, `mypy --strict` |
| T14 clips | `docs/qa/prepare_clips.py` (Phase 2) | Synthetic tones only; real clips do not exist |
| T11 keyboard | `docs/qa/mock-keyboard-check.mjs` | 81 / 81 walks, 20 / 20 scenario checks (`docs/sachi/t11-review-checklist.md` § 2a) |
| T15 | Script, notes template, native-reader sheet, request message (Phase 2) | Tasks reviewed against the app on `main`. They describe goals, not button names, so no label changes are needed |
| T18 | `docs/qa/t18-claims-inventory.md` (23 claims); `docs/qa/repo_scan.py`; `docs/qa/release-check.md` | Scan of tracked files, full history (104 commits) and the PR #21 range: nothing flagged; self-test catches keys, tokens, personal emails, user paths, audio, weights and `.env` |

## 3. Blockers: owner and exact next action

| # | Blocker | Blocks | Owner | Exact next action |
|---|---|---|---|---|
| B1 | PR #21 not reviewed or merged | The question fix on the demo build; D3 on `main` | **Sachi** (review), then **Mridul** (merge) | Sachi reviews the PR diff; Mridul merges after the gates pass. No one else pushes to it |
| B2 | No session on the demo laptop | T14 gates, pass A, startup recheck | **Mridul** | Book 30 minutes on the HP Victus with Sachi, or Claude, at the keyboard. Pull `main` after B1, then follow `gate-report.md` and `t14-results-draft.md` § 1 |
| B3 | Speech-model startup not rechecked on the new commit | Gate M2, pass B, live checks | **Claude or Mridul**, on the demo laptop | Run `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` after B1 and paste the JSON into `gate-report.md` § 4. The last pass (Q7) was on `cbbfb3c` |
| B4 | **T12** clips not recorded | T14 pass B | **Mridul** | Record the 12 `cases.json` smoke lines in his own voice, with consent, as `01`–`12` in `data/clips/` on the HP Victus (never in git). Clip 12 with kitchen noise. Then `python docs/qa/prepare_clips.py data/clips data/eval-clips` |
| B5 | **T10** seven-line mic run not done (`questions.md` Q12: pending) | Gate G8, T15, T28 | **Claude + Varun**, with Mridul speaking | Answer Q12 with a time; Claude starts `scripts.launch --mode full`, Mridul reads the 7 lines with Chrome closed, Claude logs timings in `MEMORY.md` |
| B6 | **T28** three rehearsals not done | T14 § 5 (copied), the video later | **Mridul + Claude** | After B5, rehearse 3 times and log stage timings and failures in `MEMORY.md` |
| B7 | **T27** warm-up and timings not done | Latency numbers (speech end to screen) | **Claude** | Write the warm-up steps in `WORKFLOWS.md` § 5; measure with Chrome closed; log in `MEMORY.md` |
| B8 | Mridul's sample recipe not saved | T15 Part 2 | **Mridul** | Record and save "Gajar ka halwa" with voice clips kept, on the demo laptop |
| B9 | No T15 participant | T15 | **Sachi** | Ask one person who has never seen Miraaz. Read them § 2 of the usability script; continue only with verbal consent; no name in the notes |
| B10 | No native-reader check | T15 in Hindi; T11 done | **Sachi** | Send the message in `docs/qa/native-review-request.md` with `hindi-review-sheet.md` (part A first). An English T15 session does not need it |
| B11 | Manual keyboard and screen-reader walk-through of the mock | T11 done | **Sachi** | Tab through every state; try Narrator (Windows) on S1, S7 and S9; note anything odd in the T11 checklist § 5 |
| B12 | D1 and D2 not explicitly confirmed | Record keeping only (no change needed) | **Sachi**, asking **Mridul** | One message: "D1 keep as is, D2 keep planned. OK?" Log the answer in `questions-for-mridul.md` |
| B13 | T18 draft PR does not exist | T18 check | **Claude** | Draft the README and submission text after T16. Sachi then diffs it against `t18-claims-inventory.md` |
| B14 | T25 AWS rules quote | T18 claim C6 | **Mridul** | Add the quote to `MEMORY.md` |
| B15 | Language-name spelling differs in the real app (`index.html` हिन्दी, `locale.js` हिंदी) | Consistency (T18 claim C13) | **Claude or Codex** (teammate-owned) | Sachi raises it in the team chat or on the T18 draft; recommends हिंदी to match the menu and the mock |
| — | T17 video | — | Sachi | **On hold**; not part of Phase 3 |

**Order once the blockers clear:**
1. B1;
2. B2 and B3 (T14 gates and pass A);
3. B5 and B6 (live checks), then B8 and B9 (T15);
4. B4 (pass B, as soon as the clips exist);
5. B13 (T18).

## 4. T14 run-day checklist

- [ ] On the HP Victus: `main` pulled with PR #21; venv up to date (`pip install -r requirements-dev.txt`)
- [ ] `docs/qa/gate-report.md` § 1 filled in (machine, commit, RAM, Chrome closed)
- [ ] Gates G1–G6, M1–M4; output pasted in § 4
- [ ] Pass A: both commands from `t14-results-draft.md` § 1, saved to `data/t14/`
- [ ] Clips (after T12): `prepare_clips.py` prints `12 of 12 prepared`
- [ ] Pass B: both clip commands, saved to `data/t14/`; or "not run: T12 clips not available"
- [ ] `python docs/qa/summarize_eval.py data/t14/*.txt` → pasted into the results draft
- [ ] Failures checked in **Import a recording**; one bug each for T16; no transcripts in git
- [ ] G8 and § 5 copied from T10, T27 and T28 logs, **only if those runs exist**; otherwise "not run"
- [ ] Verdict written; Mridul told; the `MEMORY.md` text handed over

## 5. Audio readiness checklist

- [ ] One consented speaker, one `cases.json` smoke line per clip; clip 12 with kitchen noise
- [ ] Originals unchanged in `data/clips/` (git-ignored), named `01`–`12`
- [ ] 16 kHz copies made with `prepare_clips.py`. It was tested on synthetic tones only, and synthetic audio is never used as T12
- [ ] Gate M2 passes on this commit
- [ ] No audio, transcripts or `data/` files staged in git (`repo_scan.py` before any commit)

## 6. T15 run-day checklist

- [x] Mridul's go-ahead
- [ ] T10 mic run passed; app warm; live mic tested; Mridul's sample recipe visible (B5, B8)
- [ ] Participant has never seen Miraaz; verbal consent on the notes sheet; no name (B9)
- [ ] Hindi lines reviewed, if the session is in Hindi (B10)
- [ ] Script card and `usability-notes.md` ready; timer
- [ ] After: Part 1 recipe deleted; notes filled; top 3 issues to Claude + Varun for T16

## 7. T18 check-day checklist

- [ ] Claude's T18 draft PR exists (B13); T14 numbers in `MEMORY.md`
- [ ] `git diff 062376f -- README.md` against `t18-claims-inventory.md`; rows copied into `release-check.md` § 1
- [ ] `python docs/qa/repo_scan.py --range origin/main...<draft head>` → P1–P3
- [ ] Required sections and honesty checks H1–H9 in `release-check.md`
- [ ] Comments posted on the draft PR; Sachi does not edit the README

## 8. What "done" will mean

| Task | Done when (`TEAM.md`) | Not done until |
|---|---|---|
| T14 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path | Gates and both passes run on the demo laptop and reported with denominators |
| T15 | Notes on where they hesitated | One real session run with consent and the notes filled in |
| T18 (check) | Every claim matches the evidence | The draft exists and every row has a verdict |
