# Phase 2 report: QA, usability and release preparation (Sachi)

Sachi Jha · 20 Dec 2026, final version 12:45 IST · branch `sachi/my-tasks` (`224dd37`, same as GitHub) · **all work uncommitted**

**Status:** every task within Sachi's ownership is finished. **Phase 2 is not closed**, because it still needs:
- Mridul's decisions and approvals (§ 6);
- a native Hindi reader;
- the external dependencies for Phase 3 (§ 7).

Nothing has been committed, pushed, staged, rebased or switched. T17 is on hold and untouched, and no Phase 3 testing was done.

## 1. Scope and rules followed

Sachi's instructions for Phase 2:
- prepare T14, T15 and the T18 check;
- resolve the findings;
- implement what is in Sachi's ownership and propose the rest;
- never invent Mridul's approval;
- preserve the Phase 1 Devanagari work.

**Ownership:**

| Area | Who owns it |
|---|---|
| `docs/qa/`, `docs/sachi/`, `web/mock/`, `docs/design/` | Sachi |
| `server/`, `tests/`, `fixtures/` | Claude and Codex |
| `PLAN.md`, `TEAM.md`, `WORKFLOWS.md`, `AGENTS.md` | Shared; Mridul approves |

**Base.** `main` is now `cbbfb3c`, 30 commits ahead of this branch's base (`fd45eb1`). All checks of team code ran on a **read-only export of `main`** in a temporary folder.

## 2. Completed work

| # | Work | Result | Where |
|---|---|---|---|
| 1 | QA environment | Python 3.13.0 venv; size checked before each install (156 MB, then 41 MB of wheels). `.venv` 619 MB, git-ignored; 5.3 GB free | local only |
| 2 | **T14 smoke plan, final** | Every expected result tied to the owner's words; two-ghee setup and core cases finalized with reasons; clip language resolved from T12; practical audio runbook on `scripts/evaluate.py`; report and bug templates. Only 2 non-blocking product choices left (D1, D2) | `docs/qa/smoke-test-plan.md` |
| 3 | **Clip helper** | `prepare_clips.py` makes 16 kHz mono copies of `01`–`12` in any audio format; never changes the originals; prints no audio or text. Tested on synthetic tones (WAV 8–48 kHz, mono and stereo, FLAC): 12 of 12 accepted by `main`'s `read_clip`; refuses missing clips and same-folder output; ruff and mypy clean | `docs/qa/prepare_clips.py` |
| 4 | **Question fix (A2/F12), built and verified, not applied** | Questions without "?" or "kya" no longer record steps, in English, Hinglish and Hindi. 44 regression tests; full suite 278 passed with the fix. Patch applies cleanly to `main` | `docs/qa/proposed-fixes.md` P1; `docs/qa/proposals/english-questions.patch` |
| 5 | Test-command corrections | Sachi's docs use only commands that run on `main`. Wording for the stale `test_dedupe.py` (P2) and the clip-language line (P3) is ready for the shared files | `proposed-fixes.md` P2, P3 |
| 6 | **Fixture review** | All 22 owner cases have passing fixtures; every finding rechecked on `main`; English, Hindi and Hinglish probe tables | `docs/qa/fixture-review.md` § 7 |
| 7 | **T11 review checklist** | All mock checks rerun (§ 4); no objective defects found, so no design file changed; mock compared with the real app | `docs/sachi/t11-review-checklist.md` |
| 8 | **T15 script, final** | 8 tasks plus 1 optional, matched to the app on `main` (finish then save; Urdu option noted); observer prompts; questions afterwards. Every spoken line in gender-neutral Hindi | `docs/qa/usability-script.md`, `usability-notes.md` |
| 9 | Hindi review sheet | 33 lines (intro 9, tasks 9, prompts 3, questions 6, script card 6), each with an English meaning and a reviewer column | `docs/qa/hindi-review-sheet.md` |
| 10 | Phase 3 readiness | Dependency tracker (T12, speech model, LLM, T10, T27, T28, approvals, branch) and run-day checklists | `docs/qa/phase-3-readiness.md` |
| 11 | Decisions and approvals list | 3 decisions with recommendations, 6 approvals, 8 items finalized from evidence | `docs/qa/questions-for-mridul.md` |
| 12 | T18 release-check template | Claims table, required sections, honesty and privacy checks | `docs/qa/release-check.md` |

## 3. Findings and their status

| Finding | Status | Action |
|---|---|---|
| F11: Hinglish and Hindi "kya" questions add steps | **Fixed on `main`** (PR #7) | Verified |
| **F12: questions without "?" or "kya" add steps.** English ("Did I add the ghee" → completed), Hinglish ("Doodh kab daalna hai", "Ghee daal doon"), Hindi ("दूध डाल दूँ") | **Open; fix ready** | P1 waiting for authorization (A1). Until it lands, avoid these phrasings in rehearsals |
| F6: English lines bypass the rules guard | **Fixed by design on `main`** (`missing_guard` holds the write) | Verified with a stub agent; P1 adds the first test for it |
| F1: test commands name missing files | **Mostly fixed on `main`** (`tests/test_halwa.py` exists). `test_dedupe.py` still named in 3 shared files | P2 (A2) |
| F5: Devanagari future intent | **Fixed on `main`** | Verified |
| Audio pass blocked for 9 clips | **Resolved, no code change.** `scripts/evaluate.py` sets starting states in a throwaway database | Runbook plus clip helper |
| Clip language contradiction | **Resolved from evidence:** the clips are the 12 Hinglish `cases.json` lines | P3 (A3) for `WORKFLOWS.md` |
| F2 (smoke 04), F9 (smoke 11) | **Product choices, not blocking** | D1, D2, each with a recommendation |
| F7 noise, F8 pause timing | **Need a live or audio run** | Phase 3 |

## 4. Test results

All on Sachi's laptop. **None of these is a T14 result.** T14 runs on the demo laptop.

**This branch**

| Run | Result |
|---|---|
| `pytest` / `ruff check .` / `mypy server` | 99 passed / clean / clean |

**`main` `cbbfb3c` (read-only export)**

| Run | Result |
|---|---|
| `pytest` / `ruff` / `mypy server` | **234 passed** / clean / clean |
| `pytest tests/test_halwa.py` | 1 passed |
| `pytest tests/test_halwa.py tests/test_delivery.py` | 18 passed |
| `pytest tests/test_store.py tests/test_pipeline.py -k "dedupe or duplicate"` | 2 passed |
| `scripts/evaluate.py`, text, rules | 23 cases: 21 correct, 2 clarified, 0 wrong writes |

**Language probes on `main`, rules only**

| Language | Correct | Notes |
|---|---|---|
| Hindi | 4 / 4 | — |
| Hinglish | 5 / 5 | — |
| English | 9 / 12 | Failures: question without "?" (F12); 2 corrections ignored (safe, missed) |

**P1 fix, on a temporary copy of `main`**

| Run | Result |
|---|---|
| New tests on unpatched `main` | **16 failed**, 28 passed |
| New tests with the fix | **44 passed** |
| Full suite with the fix | **278 passed**; ruff and mypy clean |
| `scripts/evaluate.py` with the fix | Unchanged (21 correct, 2 clarified, 0 wrong writes) |
| 64 earlier probe lines | Only the intended change |
| `git apply` on a fresh export | Clean; identical to the tested copy |

**T11 mock (Edge headless)**

| Run | Result |
|---|---|
| Language test, both languages | 9 / 9 |
| Behaviour | 26 / 26 |
| UI, reduced motion | 41 / 41 |
| Contrast and target audit, reduced motion, 8 runs | Lowest 5.27 light, 6.95 dark; 0 targets under 44 px; no overflow |
| `html-validate`, `node --check` | OK |
| Devanagari spelling variants | 0 |

**About motion.** With animation on, the headless audit samples mid-transition and reports false fails. With reduced motion the audit is clean, and the animation CSS is unchanged from Phase 1.

**Clip helper:** 12 of 12 synthetic clips prepared and accepted; both error paths refuse; ruff and mypy clean.

## 5. Files

All are in Sachi's area and uncommitted.

**Phase 1 files (Devanagari decision), unchanged by Phase 2:**
- `web/mock/index.html`, `mock.css`, `mock.js`, `ui.js`, `README.md`;
- `docs/design/copy.md`, `copy-hi-devanagari.md`, `screens.md`;
- `docs/sachi/phase-1-decisions.md`, `phase-1-final-report.md`, `phase-1-t11-report.md`.

**Phase 2 files:**

| File | State |
|---|---|
| `docs/qa/smoke-test-plan.md` | New; final |
| `docs/qa/prepare_clips.py` | New |
| `docs/qa/proposed-fixes.md` | New |
| `docs/qa/proposals/english-questions.patch` | New |
| `docs/qa/questions-for-mridul.md` | New |
| `docs/qa/fixture-review.md` | New |
| `docs/qa/usability-script.md` | New |
| `docs/qa/usability-notes.md` | New |
| `docs/qa/hindi-review-sheet.md` | New |
| `docs/qa/phase-3-readiness.md` | New |
| `docs/qa/release-check.md` | New |
| `docs/sachi/t11-review-checklist.md` | New |
| `docs/sachi/phase-2-report.md` | New (this file) |
| `docs/SACHI-IMPLEMENTATION-PLAN.md` | Status lines |

**Not touched:** `server/`, `tests/`, `fixtures/`, `web/` outside `web/mock/`, `TEAM.md`, `MEMORY.md`, `PLAN.md`, `AGENTS.md`, `WORKFLOWS.md`, `DECISIONS.md`.

## 6. Approval checklist

### Mridul

| # | Item | Recommendation | Status |
|---|---|---|---|
| D1 | Smoke 04: is the full sentence as evidence enough? | Keep as is | ☐ pending |
| D2 | Smoke 11: planned step or nothing? | Keep planned | ☐ pending |
| D3 | One Hindi vocabulary for mock and app | Use the app's terms | ☐ pending |
| A1 | Apply P1 (question fix and 44 tests) | Approve | ☐ pending |
| A2 | Apply P2 (`test_dedupe.py` wording) | Approve | ☐ pending |
| A3 | Apply P3 (clip language in `WORKFLOWS.md`) | Approve | ☐ pending |
| A4 | Run T14 on the demo laptop (pass A now, pass B after T12) | Approve | ☐ pending |
| A5 | T15 go-ahead: script, data plan, participant (Q-3), sample recipe | Approve | ☐ pending |
| A6 | T11 review | — | ☐ pending |
| — | Override any item finalized from evidence (`questions-for-mridul.md` § 3) | — | ☐ optional |

### Others

| Item | Who | Status |
|---|---|---|
| Native-reader check of the T15 Hindi (`hindi-review-sheet.md`) and the Phase 1 copy | A native Hindi reader | ☐ pending |
| Commit and push of Phase 1 and Phase 2 | Sachi | ☐ pending |
| Branch behind `main`: update it, or open a fresh PR from `main` | Sachi | ☐ pending |
| Manual keyboard walk-through of the mock | Sachi | ☐ pending |

## 7. External dependencies for Phase 3

Full tracker: `docs/qa/phase-3-readiness.md`.

| Dependency | Owner | Status on `main` |
|---|---|---|
| T12: 12 consented clips | Mridul | todo |
| Speech model on the demo laptop | Claude / Mridul | Files present and verified; launcher check on current `main` not yet recorded |
| T10: seven-line mic run | Claude + Varun | review; mic run not done |
| T28: 3 rehearsals | Mridul + Claude | todo |
| T27: warm-up and timings | Claude | todo |

T14 pass A can run as soon as Mridul approves (A4). Pass B waits for T12. T15 waits for T10, A5 and the sample recipe.
