# Phase 2 report: QA, usability and release preparation (Sachi)

Sachi Jha · 20 Dec 2026, updated 14:00 IST after Mridul's approvals · branch `sachi/my-tasks`

**Status.** Mridul's approvals were relayed by Sachi.
- **Done:** the approved fixes are applied and tested; D3 and the T11 corrections are done; the branch is merged level with `main` locally.
- **Not done:** Phase 3 testing on the demo laptop. T14, T15, T10, T27 and T28 have **not** been performed; the T12 clips do not exist; no native reader has been asked yet.
- **Git:** nothing has been pushed. T17 is on hold and untouched.

## 1. Approvals received (relayed by Sachi, 20 Dec)

| # | Item | Result |
|---|---|---|
| A1 | P1: questions never record a step | **Applied** (§ 3) |
| A2 | P2: `test_dedupe.py` wording | **Applied** in `PLAN.md` (2), `TEAM.md` (1), `WORKFLOWS.md` (1) |
| A3 | P3: clip-language wording | **Applied** in `WORKFLOWS.md` § 3 |
| D3 | One Hindi vocabulary, using the app's terms | **Applied:** 40 strings in `web/mock/` and the copy doc (§ 4) |
| A6 | T11 review | **Approved.** No per-row comments, so D3 was the only correction |
| A4 | Run T14 on the demo laptop | Approved; **not run**: no access to the demo laptop from this session (§ 5) |
| A5 | T15 go-ahead | Approved; **not run**: waits for T10, a participant and the sample recipe (§ 6) |
| D1, D2 | Smoke 04 and 11 product choices | Read as approved as recommended; no change needed. **Sachi to confirm with Mridul** |

## 2. Branch synchronization

**Before.** `sachi/my-tasks` was 1 commit ahead of `main` and 56 behind (`main` `062376f`, merge base `fd45eb1`). No file was changed on both sides.

**Plan.**
1. Rehearsed in a throwaway clone first: 0 conflicts, 236 tests passed, and 280 with P1.
2. Sachi chose **commit, then merge** (no rebase, no force-push).

**Done (local only, not pushed).** Staged only by exact path, after a secrets scan:

| Commit | What |
|---|---|
| `98c59a5` | Phase 1: Hindi in Devanagari in the T11 mock (11 files) |
| `961d714` | Phase 2: QA, usability and release-check docs (14 files) |
| `c36ba10` | `git merge --no-ff origin/main`: no conflicts |

The author is Sachi's GitHub noreply address. After the merge the branch is 4 ahead of `main` and 0 behind; the gates gave 236 passed, ruff and mypy clean. The Phase 1 and Phase 2 work is preserved: the commits contain the exact files from before.

**Uncommitted on top, for Sachi to review:**
- P1: `server/rules.py`, `tests/test_questions_and_english.py`;
- P2 and P3: `PLAN.md`, `TEAM.md`, `WORKFLOWS.md`;
- D3: `web/mock/*`, `docs/design/copy-hi-devanagari.md`;
- this round's doc updates.

**Next, with Sachi's approval:**
1. commit these changes;
2. push `sachi/my-tasks`;
3. open a PR to `main`, which Mridul merges.

## 3. P1: the question fix

**Change.**
- `server/rules.py` +25 / −1 adds `_is_question`.
- A line is a question if it:
  - ends with "?";
  - starts or ends with "kya";
  - starts like an English question (should, did, do I/we, can I, is it, how much…);
  - ends like a Hindi or Hinglish request for permission (doon, daalun, दूँ, डालूँ…);
  - has a question word (kab, kitna, कब, कितना…) and ends with hai, chahiye or है.
- A question records nothing.

**New tests.** `tests/test_questions_and_english.py` has 44 tests:
- 26 questions in English, Hinglish and Hindi, with and without "?";
- 11 statements that must still record, including milk, "Do chamach ghee daala" and "Is mein doodh daalo";
- 5 English no-change lines, including the onion check;
- 2 tests with a stub agent.

| Evidence | Result |
|---|---|
| New tests on `main` without the fix (`cbbfb3c`) | 16 failed, 28 passed: the bug is real |
| New tests with the fix | **44 / 44** |
| Full suite, merged branch with the fix | **280 passed**; ruff clean; mypy clean (23 files) |
| `python -m scripts.evaluate` (23 cases, text, rules) | 21 correct, 2 clarified, 0 wrong writes, unchanged by the fix |
| Documented commands | `test_halwa.py` 1 passed; `test_halwa.py` + `test_delivery.py` 18 passed; `test_store.py` + `test_pipeline.py -k "dedupe or duplicate"` 2 passed |

Fixtures and expected outputs were not changed.

## 4. D3 and the T11 review

**D3.** 40 Hindi strings in `web/mock/` now use the app's words:

| Concept | Before | Now |
|---|---|---|
| Save | सेव | सहेजें / सहेजी गई |
| Delete a recipe | डिलीट | मिटाएँ (as in the app) |
| Voice clips | क्लिप | आवाज़ |
| Text only | टेक्स्ट | लिखे शब्द |
| Not specified | बताया नहीं | नहीं बताया |
| Cue | निशानी | संकेत |
| Needs confirmation | पक्का नहीं | पुष्टि करें |
| Method | विधि | बनाने की विधि |
| Original words | असली शब्द | मूल शब्द |
| Cancel, Skip, skip link, back | — | the app's forms |

- **Unchanged:** English mode, the cook's words, layout and behaviour.
- **Mapping:** `docs/design/copy-hi-devanagari.md` § 10.
- **Correction to my earlier note:** the app uses मिटाएँ to delete a recipe; हटाएँ is only for removing a step or photo.

**Checks after D3** (Edge headless, reduced motion):

| Check | Result |
|---|---|
| Language test | 9 / 9; 0 Latin interface strings in Hindi; 32 / 32 announcements in Devanagari; English identical to before |
| Behaviour | 26 / 26 |
| UI | 41 / 41 |
| Contrast and targets, 8 runs | lowest 5.27 light, 6.95 dark; 0 targets under 44 px; no overflow |
| `html-validate`, `node --check` | OK |
| Spelling | 0 Devanagari spelling variants |
| External URLs | none |

**T11 review.** Mridul approved it. No row comments arrived, and no other objective defect was found. **T11 still needs:**
- the native-reader check;
- Sachi's manual keyboard walk-through.

After those, Sachi marks T11 done in `TEAM.md`. Checklist: `docs/sachi/t11-review-checklist.md`.

## 5. T14 (text testing on the demo laptop)

- **Not run.** This session's machine is an **HP ProBook 440 G6** (i5-8265U, Intel UHD 620, no model files). It is not the official HP Victus (i5-12450H, RTX 2050), and no session on the demo laptop was available.
- **Preview on the ProBook, not a T14 result:** 280 tests; `scripts.evaluate` text/rules 21 correct, 2 clarified, 0 wrong writes. The agent mode wasn't run: there is no model on this laptop.
- **Speech-model startup evidence:** the only record is Claude's run on the demo laptop on `cbbfb3c` (`questions.md` Q7):
  - launcher `"correction": "agent"`, speech `pinned`;
  - warm-up Whisper 5.8 s, Qwen 8.1 s;
  - `install.py --check-assets` 8/8.

  Sachi has not rechecked it. The T14 checklist starts by rerunning the launcher on the commit that includes P1 and pasting the output.
- **Pass B (audio):** pending until Mridul records the T12 clips. No clips were made up or synthesized.
- **Run card:** `docs/qa/phase-3-readiness.md` § 4; full plan in `docs/qa/smoke-test-plan.md`.

## 6. T15 (usability)

**Ready:**
- script with gender-neutral Hindi;
- notes template;
- Mridul's go-ahead recorded.

**Not run, and nobody recruited.** Before a session:
- the T10 mic run on the demo laptop;
- Mridul's sample recipe;
- a participant who agrees, with verbal consent and no name kept;
- for a Hindi session, the native-reader check.

The consent and privacy rules are in `docs/qa/usability-script.md` § 2: the participant reads scripted lines, uses text-only mode, and their recipe is deleted afterwards.

## 7. Native Hindi reader

**Not arranged yet.** Sachi must choose and ask the reviewer. `docs/qa/native-review-request.md` has:
- a ready message in English and Hindi;
- the two parts to check: the T15 script (33 lines, first) and the mock copy (about 115 lines);
- a log table (initials only).

## 8. Test summary

| Where | Run | Result |
|---|---|---|
| Merged branch with P1 (ProBook) | `pytest` / `ruff` / `mypy server` | 280 / clean / clean |
| Merged branch, before P1 | `pytest` | 236 passed |
| `main` `cbbfb3c` (earlier) | new tests without the fix | 16 failed, 28 passed |
| Merged branch with P1 | `scripts.evaluate` text/rules | 21 correct, 2 clarified, 0 wrong writes |
| Mock after D3 | language, behaviour, UI, audits | 9/9, 26/26, 41/41, 8/8 clean |
| Clip helper | synthetic tones only | 12 of 12 accepted; error paths refuse |
| Demo laptop | T14, launcher recheck, T10, T27, T28 | **Not performed** |

## 9. Files changed this round (uncommitted)

| File | Change |
|---|---|
| `server/rules.py` | P1 (+25, −1) |
| `tests/test_questions_and_english.py` | New, 44 tests |
| `PLAN.md`, `TEAM.md`, `WORKFLOWS.md` | P2, P3 (wording only) |
| `web/mock/index.html`, `mock.js`, `ui.js` | D3 (40 strings, Hindi mode only) |
| `docs/design/copy-hi-devanagari.md` | D3 and § 10 |
| `docs/sachi/t11-review-checklist.md` | Approval, D3, remaining items |
| `docs/qa/proposed-fixes.md`, `questions-for-mridul.md`, `smoke-test-plan.md`, `usability-script.md`, `fixture-review.md`, `phase-3-readiness.md` | Status updates |
| `docs/qa/native-review-request.md` | New |
| `docs/sachi/phase-2-report.md`, `docs/SACHI-IMPLEMENTATION-PLAN.md` | This report; status line |

**Not touched:** `fixtures/`, `server/` other than `rules.py`, `tests/` other than the new file, `web/` outside `web/mock/`, `MEMORY.md`, `AGENTS.md`, `DECISIONS.md`, T17.

## 10. Remaining

### Sachi

| Item | Status |
|---|---|
| Review the uncommitted changes; approve commit, push and the PR | ☐ |
| Confirm D1 and D2 with Mridul | ☐ |
| Ask a native Hindi reader (`native-review-request.md`) | ☐ |
| Keyboard walk-through of the mock | ☐ |
| Recruit a T15 participant, with consent | ☐ |

### Mridul and the team

| Item | Owner | Status |
|---|---|---|
| Merge the PR (P1, P2, P3, D3, docs) | Mridul | ☐ after the PR |
| Record the T12 clips | Mridul | ☐ todo |
| Sample recipe for T15 | Mridul | ☐ |
| Demo-laptop session for T14; launcher recheck with P1 | Mridul / Claude | ☐ |
| T10 seven-line mic run | Claude + Varun, Mridul speaks | ☐ not done |
| T27 warm-up and timings | Claude | ☐ not done |
| T28 three rehearsals | Mridul + Claude | ☐ not done |
