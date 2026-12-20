# Fixture review (read-only)

By Sachi (QA role), 20 Dec 2026, Phase 2. Commit reviewed: `224dd37` (`main` `fd45eb1` plus Sachi's Phase 0/1 docs, so `fixtures/`, `tests/` and `server/` are as on `main`).

> **Status, 12:30 IST:** § 2–§ 6 describe the old base commit (`fd45eb1`). For the current state on `main` `cbbfb3c`, read **§ 7**. Open items now live in `docs/qa/questions-for-mridul.md` (decisions) and `docs/qa/proposed-fixes.md` (fixes).

**No fixture, test or server file was changed.** This file reports what I found. Claude owns the fixtures (T22, T23) and decides what to change. Mridul decides anything about cooking.

## 1. Method

1. Read `fixtures/halwa.json` (7 lines), `fixtures/edge.json` (34 cases), `tests/harness.py`, `tests/test_fixtures.py`, `references/contracts/cases.json` and `references/baseline-pitfalls.csv`.
2. Ran the gates in a local venv: `pytest` 99 passed, `ruff` clean, `mypy server` clean.
3. Ran **20 extra probe lines** through the same test driver the fixture tests use (`tests.harness.Driver`: rules → reducer → cue policy, **no agent**). The probe scripts lived outside the repo and changed nothing. They show what the **rules-only** path does. With the agent on, the pipeline also asks the agent; the rules then act as a guard (`server/pipeline.py`).

## 2. Coverage map: owner cases → fixtures

| Owner case (`cases.json`) | Fixture | Fixture passes | Probe with the owner's exact words |
|---|---|---|---|
| Demo 1–5 | `halwa.json` h2–h6 | yes | Demo 5 written with the owner's `;` (fixture uses `,`): answer attached, milk amount still empty. OK |
| Smoke 01 | `halwa.json` h2; `devanagari_add` | yes | — |
| Smoke 02 | `bare_correction_current` | yes | — |
| Smoke 03 | `owner03_fragment_join` | yes | — |
| Smoke 04 | `owner04_inline_repair` | yes | See F2 |
| Smoke 05 | `halwa.json` h4; `devanagari_correct` | yes | — |
| Smoke 06 | `two_ghee_ambiguous` | yes | Owner's text has no comma, fixture has one. Without the comma: still asks "Shuru wala ghee ya baad wala?". OK |
| Smoke 07 | `owner07_nahi_dahi`; `dahi_vs_dhai` | yes | — |
| Smoke 08 | `owner08_dahi_instruction` | yes | — |
| Smoke 09 | `new_instruction_not_correction` | yes | Fixture starts from demo-through-2; owner says demo-through-1. From demo-through-1: new ghee step 2½, first ghee unchanged. OK |
| Smoke 10 | `owner10_ghee_mat` | yes | — |
| Smoke 11 | `owner11_kal_planned` | yes | See F9 |
| Smoke 12 | `owner12_no_punctuation` (text only) | yes | Noise can only be judged on audio (F7) |
| Control 1 | `control_two_statements`; `cue_control_asks` | yes | — |
| Control 2 | `control_known_cue_tab` | yes | — |
| Control 3 | `opening_step_no_question`; `halwa.json` h3 | yes | — |
| Control 4 | `hypothetical` | yes | — |
| Control 5 | `neg_past` | yes | — |
| Cue question text | `halwa.json` a1, `assistant_line_ignored` | yes | — |

**All 22 owner cases have a passing fixture.** Gaps are in variants and in the pitfalls list, below.

## 3. Pitfalls list → fixtures

| Pitfall (`baseline-pitfalls.csv`) | Expected | Fixture | Rules-only probe |
|---|---|---|---|
| "Agar chaar pyaaz lete toh swaad badal jaata." (hypothetical) | skip | `hypothetical` | covered |
| "Do chamach ghee bilkul nahi daala tha." (negation) | skip | `neg_past` | covered |
| "Mixer mein pyaaz daalna zaroori hai kya" (question, no `?`) | skip | **none** | **Adds a completed onion step. Wrong** (F11) |
| "Kal humne chaar pyaaz liye the, aaj ginne bhool gaye." (previous batch) | skip | none | Nothing written. OK |
| "हमारी पड़ोसन दो चम्मच घी डालती है, मैं तो अंदाज़ से डालती हूँ।" (another cook) | skip | none | Nothing written. OK |
| "Mummy ne poocha ki chaar pyaaz le loon" (reported question) | skip | none | Nothing written. OK |

## 4. Findings

Ordered by importance. "Owner" is who should decide or fix. Sachi only reports.

| # | Finding | Evidence | Why it matters | Suggested owner |
|---|---|---|---|---|
| **F11** | **A cooking question adds a "done" step when the rules decide alone.** "Doodh daalna zaroori hai kya?" (with or without `?`) adds a **completed** milk step to the halwa. "Kya ghee aur daalna hai" adds a completed second ghee. "Mixer mein pyaaz daalna zaroori hai kya" (a listed pitfall) adds a completed onion step. "Cheeni daalni hai kya" correctly writes nothing | Rules-only probes through `tests.harness.Driver`, start state demo-through-2 | A **silent wrong update** in the rules-only path. That path is the labelled fallback when the agent is unavailable (D-017) and the replay path. With the agent on, a disagreement writes nothing, but if the agent also proposes an add, it is written. Not one of the 12 owner cases, but it is on the halwa dish | Claude (`server/rules.py`; add the pitfall as a fixture first) |
| **F1** | **The documented demo-path command does not run.** `AGENTS.md` line 52 says `python -m pytest tests/test_halwa.py`; that file does not exist ("no tests ran"). `test_dedupe.py` is also named in `PLAN.md`, `TEAM.md` and `WORKFLOWS.md` but does not exist. The halwa tests are in `tests/test_fixtures.py` (`-k halwa`, 2 tests); dedupe is tested in `test_store.py` and `test_pipeline.py` | `pytest tests/test_halwa.py` → no tests ran; grep of the docs | A gate that cannot run gives a false sense of safety, and T14 must report each gate | Claude (docs or a test file rename); Mridul approves |
| **F6** | **English lines get no rules check.** "I added two spoons of ghee." and "No, it was two and a half spoons." → rules return nothing. In the live pipeline, the guard then has no opinion and the agent's proposal is written after schema validation only (`server/pipeline.py`, `_agrees` returns True when the guard is None). **Also:** `WORKFLOWS.md` § 3 says the 12 clips include English and mixed speech, but all 12 smoke texts in `cases.json` are Hinglish | Probes P8, P9; `pipeline.py` lines 38–41 | English clips depend on the agent alone. Q for Mridul: do any of the 12 clips contain English? If yes, which case IDs? | Mridul (T12 clip list); Claude (whether to add English fixtures) |
| **F5** | **Devanagari coverage is thin and uneven.** Only add and correct have Devanagari fixtures. Probes: "नहीं, दही चम्मच।" asks dahi or dhai (OK); "घी मत डालना।" writes nothing (OK); "अब दही डालो।" adds dahi instruction (OK); **"कल घी डालेंगे।" → rules return nothing**, while the Roman "Kal ghee daalenge." gives a planned ghee step | Probes P4–P7 | Whisper often writes Hindi in Devanagari. The future-intent line then falls to the agent alone (as in F6). Safe in rules-only mode (nothing written), but inconsistent | Claude (T23 spelling variants) |
| **F2** | **"Preserve original phrase" (smoke 04) is not checked.** After "Do chamach ghee daala, nahi dhai chamach." the step shows 2½ with amount text "dhai" and no trace of "do" in the step. The fixture checks qty and that no revision was recorded, nothing about the original phrase | Probe P3 | The owner's expected result has two parts; the fixture checks one. The utterance text is stored with the utterance, which may be what "preserve" means | Mridul says what it means; Claude adds the check |
| **F9** | **Smoke 11 adds a planned step.** "Kal ghee daalenge." creates a ghee step with phase "planned". The owner says "no completed addition", so this is allowed, but it is a product choice | `owner11_kal_planned` | The recipe screen will show a planned ghee step. Mridul should confirm that is wanted (versus nothing) | Mridul |
| **F3** | **Owner wording differs slightly from the fixtures** in punctuation (smoke 06 comma; demo 5 `;` vs `,`). All pass in probes | Probes P1, P12 | Low risk; using the owner's exact strings as extra fixtures would lock it in | Claude (T23) |
| **F4** | **Smoke 09 start state differs** (fixture demo-through-2, owner demo-through-1). Passes from both | Probe P2 | Low risk | Claude (T23), optional |
| **F7** | **Noise (smoke 12) can only be judged on audio.** Text probes with likely recognition slips still correct the right entry: "pehle" dropped → OK; lower case, "dala", "chammach", no danda → OK | Probes P10, P11 | Good sign for pass B; the real check is the clip | Sachi (T14 pass B) |
| **F8** | **Pause timing is not a fixture check.** Fixtures check that the cue question opens on "Ab doodh daalo."; `tests/test_cue.py` checks the quiet-time rule. Whether it waits for a real pause is only visible live | `test_cue.py` (`due_before_quiet`, `due_at_or_after_quiet`) | T10 and T14 must note the actual gap | Sachi (T14), Claude (T10) |

## 5. What looks solid

- Every owner case has a fixture that passes, and the halwa test checks each line's state before the next line is supplied.
- Negation, future intent, hypotheticals, dahi versus dhai, two-ghee ambiguity, a correction back to the old value, assistant lines ignored, and Devanagari add and correct are all covered.
- `test_halwa_correction_keeps_history` checks the append-only history (2 → 2½ from h4).
- Duplicate delivery, restart and reopen, and stale proposals are covered in `test_pipeline.py` and `test_store.py`.

## 6. Questions raised (superseded)

**Superseded at 12:30 IST.** FQ1 and FQ2 → `proposed-fixes.md` P1 and P2. FQ3 → resolved from T12 evidence (Hinglish clips; P3). FQ4 → decision D1. FQ5 → decision D2. The table is kept for history.

| Q | For | Question |
|---|---|---|
| FQ1 | Claude | Should F11 (questions adding steps) be fixed before Gate 4, given the rules-only path is the fallback and replay path? |
| FQ2 | Claude / Mridul | Fix F1 by correcting the docs to `tests/test_fixtures.py -k halwa`, or by splitting the halwa tests into `tests/test_halwa.py`? |
| FQ3 | Mridul | Do any of the 12 clips contain English or mixed speech (F6)? |
| FQ4 | Mridul | What must "preserve original phrase" show for smoke 04 (F2)? |
| FQ5 | Mridul | Should "Kal ghee daalenge." show a planned ghee step, or nothing (F9)? |

## 7. Recheck on `main` at `cbbfb3c` (20 Dec, 11:00 IST)

**Method:**
- Exported `main` read-only to a temporary folder (no branch switch or merge).
- Installed its 5 new pinned packages (41 MB) in the local venv.
- Ran the gates.
- Reran all 20 probes, plus 21 new English, Hindi and Hinglish lines.
- Ran `main`'s own `scripts/evaluate.py` (text, rules only).

**Results:**
- **Gates on `main`:** `pytest` **234 passed**, `ruff` clean, `mypy server` clean (23 files).
- **`scripts/evaluate.py`, text, rules only:** 23 cases, **21 correct and 2 clarified, 0 wrong writes, 0 missed**. This was on Sachi's laptop, not the demo laptop, so it is not a T14 result.

| # | Status on `main` | Evidence |
|---|---|---|
| F11 questions add a step | **Fixed** for Hinglish and Hindi (PR #7: pitfall fixtures and rule fixes). "Doodh daalna zaroori hai kya" (with and without `?`), "Kya ghee aur daalna hai", "Mixer mein pyaaz daalna zaroori hai kya", "क्या दूध डालना ज़रूरी है?" and "Kya main milk add karun?" all record nothing. `fixtures/pitfalls.json` has `pit_question_no_punct` | Probes; `tests/test_pitfalls.py` |
| **F12 (new)** questions without `?` or "kya" | **Fixed on `sachi/my-tasks`** (P1, approved by Mridul, applied 20 Dec, uncommitted); reaches `main` with the PR. Before the fix: In rules-only mode each of these adds a step: English ("Should I add more ghee", "Did I add the ghee" → completed, "Do we add milk now", "Is it time to add milk", "How much milk should I add"), Hinglish ("Doodh kab daalna hai", "Kitna doodh daalna hai", "Ghee daal doon") and Hindi ("दूध कब डालना है", "दूध डाल दूँ"). Cause: a line counts as a question only if it ends in `?` or starts or ends with "kya" | 16 of the 44 proposed tests fail on `main`; all 44 pass with the fix; full suite 278 passed on `cbbfb3c` and 280 on `062376f`. `docs/qa/proposed-fixes.md` P1 |
| F1 missing test files | **Mostly fixed.** `tests/test_halwa.py` now exists; the `AGENTS.md` command runs (1 passed) and the `WORKFLOWS.md` command `pytest -q tests/test_halwa.py tests/test_delivery.py` runs (18 passed). **Still stale:** `test_dedupe.py` is named in `PLAN.md` (2 places), `TEAM.md` and `WORKFLOWS.md` but does not exist (`pytest tests/test_dedupe.py` → no tests ran). Proposed wording: P2 | Commands run on the export |
| F6 English bypasses the guard | **Fixed by design.** `server/pipeline.py` `_conflict`: with no rules reading, an agent `add`, `correct` or `answer` is held as pending (`guard_disagreement`, `conflict_field: missing_guard`); only `no_change` and `clarify` pass. English add, instruction, future, negation, hypothetical, reported speech and another cook now get correct rules readings. English corrections ("No, it was two and a half spoons.") record nothing: safe, but they count as missed. **No test covers the missing-guard path yet;** P1 adds one | Probes; stub-agent tests in P1 |
| F5 Devanagari future | **Fixed.** "कल घी डालेंगे।" → planned ghee step, same as the Roman form | Probe |
| F3, F4 wording and start state | **Covered.** `fixtures/variants.json` (spelling variants) and `scripts/evaluate.py` uses the owner's demo-through-1 start for smoke 09 | `tests/test_variants.py`; `scripts/evaluate.py` |
| F2 "preserve original phrase" | **Open: needs Mridul's decision** (D1; recommendation: keep as is) | Unchanged |
| F9 planned step for "Kal ghee daalenge." | **Open: needs Mridul's decision** (D2; recommendation: keep planned). Still a planned step on `main` | Unchanged |
| F7 noise, F8 pause timing | **Open: only a live or audio run can check them** (T14 pass B, T28) | — |

**English, Hindi and Hinglish check on `main`, rules only (21 lines)**

| Group | Lines | Result |
|---|---|---|
| English | 12 | add, instruction, future (planned), negation, past negation, hypothetical, reported, other cook: correct. Question with `?`: nothing recorded. **Question without `?`: adds a step (F12).** Two corrections: nothing recorded (safe, missed) |
| Hindi (Devanagari) | 4 | question, negation, add, named correction: all correct |
| Hinglish | 5 | question, suggestion ("daal sakte ho agar chaho"), mixed question, completion, instruction: all correct |
