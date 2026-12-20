# Phase 3 report: preparation (Sachi)

Sachi Jha · 20 Dec 2026 · branch `sachi/my-tasks` (`a95c484`, the same as GitHub and PR #21) · **all changes uncommitted and local**

**Status.**
- **Done:** every Phase 3 task that is approved and unblocked.
- **Not done:** T14 and T15 have **not** run. That needs the demo laptop, the T12 clips, the T10 mic run and a participant.
- **Not touched:** nothing pushed; no new PR; `main` and teammate code unchanged; PR #21 not merged; T17 untouched.

## 1. Completed

| # | Task | Result | File |
|---|---|---|---|
| 1 | T14 gate report template | Gates G1–G8 from `AGENTS.md`, plus models and startup M1–M4 (M2 is the speech-model startup evidence for the commit), paste blocks and the result. G8 (live run) must say "not run" unless T10 and T28 happened | `docs/qa/gate-report.md` |
| 2 | T14 results draft | Log commands that save to `data/t14/` (git-ignored); pass A and B tables with the right denominators (23 and 12); failures with a core flag; live and timing (copied only if those runs exist); verdict; the text for `MEMORY.md` | `docs/qa/t14-results-draft.md` |
| 3 | T14 summary helper | Builds the tables from saved logs and counts core silent wrong updates. It prints only the tool's own result lines (no transcript can leak) and reads UTF-16 logs, because Windows PowerShell's `>` writes UTF-16 (confirmed on this laptop) | `docs/qa/summarize_eval.py` |
| 4 | Smoke plan defect fixed | The audio table's denominator was "/ 11" for 12 clips. The report template moved to the results draft with "/ 12"; the runbook now saves and summarizes the logs | `docs/qa/smoke-test-plan.md` |
| 5 | T11 automated keyboard check | Real key presses in headless Edge across all 27 states at 1280 and 360 px, in हिंदी and English. **81 / 81 walks clean** (2,229 Tab stops); **20 / 20** scenario checks (skip link, consent by Space and arrows, delete dialog trap and Escape, question Skip, phone menu trap and Escape, Shift+Tab order). Focus outline contrast at least 5.46 : 1 | `docs/qa/mock-keyboard-check.mjs`; results in `docs/sachi/t11-review-checklist.md` § 2a |
| 6 | Privacy and secrets scan | Checks tracked files, history and a PR range for audio, weights, databases, secret files and key, token, email and user-path patterns. Prints paths and pattern names only | `docs/qa/repo_scan.py` |
| 7 | T18 preparation | 23 claims from the current README, each with the evidence to check and what is known today; the release check now points to the scan and inventory | `docs/qa/t18-claims-inventory.md`, `docs/qa/release-check.md` |
| 8 | Blocker review | 15 blockers, each with an owner and an exact next action; run-day checklists for T14, audio, T15 and T18 | `docs/qa/phase-3-readiness.md` |
| 9 | Plan status | Phase 3 status line and the changes from the original plan | `docs/SACHI-IMPLEMENTATION-PLAN.md` |

**T15 preparation, reviewed and unchanged.** The tasks describe goals, not button names, so they hold for the current app. The consent and privacy rules stand. The session waits for T10, Mridul's sample recipe and a participant.

## 2. Findings for teammates (reported, not fixed)

| # | Finding | Owner | Where it goes |
|---|---|---|---|
| F1 | The language name is spelled two ways in the real app: header `web/index.html` हिन्दी, menu `web/locale.js` हिंदी (the mock and D3 use हिंदी). The README quotes the header | Claude or Codex | Team chat or the T18 draft PR; recommend हिंदी |
| F2 | 96 of 104 commits use a non-noreply author email. History cannot change without a force-push; this is information for T19 when the repo goes public | Mridul (T19) | T19 checklist |

## 3. Test results

All on Sachi's ProBook. **None of these is a T14 or T15 result.**

| Run | Result |
|---|---|
| `pytest -q` / `ruff check .` / `mypy server` on `a95c484` plus the uncommitted docs | 280 passed / clean / clean (23 files) |
| Keyboard check | 81 / 81 walks, 20 / 20 scenario checks; exit 0 |
| `summarize_eval.py` on a real text log | 23 / 23, 21 correct, 2 clarified, 0 wrong writes; 0 lines ignored |
| `summarize_eval.py` on a synthetic format test (invented values, not results) | Tables correct; 2 junk lines counted and **not printed**; the core wrong write flagged as NO-GO |
| `summarize_eval.py` on a UTF-16 log | Same table as UTF-8 |
| `repo_scan.py`, tracked files (214) and full history (104 commits) | Nothing flagged |
| `repo_scan.py --range origin/main...HEAD` (PR #21) | Nothing flagged; all 8 commits use the noreply address |
| `repo_scan.py` self-test | Catches AWS, GitHub and Hugging Face tokens, personal emails, real user paths, `.wav`, `.gguf`, `.env`; ignores example paths |
| `ruff` and `mypy --strict` on the three Python helpers | Clean |

## 4. Unresolved blockers (owner and next action in `docs/qa/phase-3-readiness.md` § 3)

| Blocker | Owner |
|---|---|
| PR #21 review and merge | Sachi, then Mridul |
| Demo-laptop session (T14 gates, pass A, startup recheck) | Mridul (Claude can run it) |
| T12 clips (pass B) | Mridul |
| T10 seven-line mic run (G8, T15) | Claude + Varun, Mridul speaks |
| T28 rehearsals, T27 timings | Mridul + Claude; Claude |
| Sample recipe, T15 participant | Mridul; Sachi |
| Native-reader check; manual keyboard and screen-reader walk-through | Sachi |
| T18 draft PR, T25 quote | Claude; Mridul |
| D1 and D2 explicit confirmation | Sachi asks Mridul |

## 5. Files changed (uncommitted, Sachi's areas only)

| File | Change |
|---|---|
| `docs/qa/gate-report.md` | New |
| `docs/qa/t14-results-draft.md` | New |
| `docs/qa/summarize_eval.py` | New |
| `docs/qa/repo_scan.py` | New |
| `docs/qa/mock-keyboard-check.mjs` | New |
| `docs/qa/t18-claims-inventory.md` | New |
| `docs/sachi/phase-3-report.md` | New (this file) |
| `docs/qa/smoke-test-plan.md` | § 7 moved to the results draft (fixes "/ 11"); runbook step |
| `docs/qa/phase-3-readiness.md` | Blockers, ready list, checklists |
| `docs/qa/release-check.md` | Pointers to the scan and inventory |
| `docs/sachi/t11-review-checklist.md` | § 2a keyboard results; § 5 items |
| `docs/SACHI-IMPLEMENTATION-PLAN.md` | Phase 3 status |

**Not touched:** `server/`, `tests/`, `fixtures/`, `web/` (including `web/mock/`), `PLAN.md`, `TEAM.md`, `WORKFLOWS.md`, `MEMORY.md`, `AGENTS.md`, `DECISIONS.md`.

**Note on Git.** These files are uncommitted on `sachi/my-tasks`. Pushing them now would add them to PR #21. Recommended: keep them local until PR #21 is merged, then put them on a new branch from `main` (the plan's `w/sachi/t14-t15-results`), with Sachi's approval.
