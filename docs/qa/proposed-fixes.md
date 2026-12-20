# Proposed fixes for teammate-owned files (waiting for authorization)

By Sachi (QA), 20 Dec 2026, final version 12:30 IST. Checked against `main` at `cbbfb3c`.

**Nothing here is applied to the repository.**
- `server/rules.py` and `tests/` belong to Claude and the Codex integration.
- `PLAN.md`, `TEAM.md` and `WORKFLOWS.md` are shared files that Mridul approves.

There is also a practical reason not to apply P1 on `sachi/my-tasks`: the branch has the *older* `server/rules.py`, from before PR #7. A change there would not match `main` and would conflict when merged. P1 is written against `main`.

| # | Finding | Files | Approve | Status |
|---|---|---|---|---|
| P1 | F12: questions without "?" or "kya" are recorded as steps | `server/rules.py` (+21 lines, 1 removed), new `tests/test_questions_and_english.py` (44 tests) | Mridul, then Claude or Codex applies | Patch ready and verified |
| P2 | F1: `test_dedupe.py` named in docs but does not exist | `PLAN.md` (2), `TEAM.md` (1), `WORKFLOWS.md` (1) | Mridul | Wording ready |
| P3 | `WORKFLOWS.md` § 3 says the 12 clips include English and mixed speech; T12 and `scripts/evaluate.py` use the 12 Hinglish `cases.json` lines | `WORKFLOWS.md` (1 line) | Mridul | Wording ready |

## P1. Questions never record a step

**Problem.**
- `server/rules.py` treats a line as the cook's question only if it ends with `?` or starts or ends with "kya". Speech recognition often drops the `?`.
- In a rules-only run, each of these then **adds a step**, often marked completed. That breaks hard rule 5 and is a silent wrong update.
- With the agent on, the same happens if the agent misreads the line too.

| Language | Lines that add a step on `main` |
|---|---|
| English | "Should I add more ghee", "Do I need to add milk", "Do we add milk now", "Can I add the milk now", "Shall I add sugar", "**Did I add the ghee**" (→ completed), "Is it time to add milk", "How much milk should I add" |
| Hinglish | "Doodh kab daalna hai", "Kitna doodh daalna hai", "Doodh kaise daalna hai", "Ghee daal doon" |
| Hindi | "दूध कब डालना है", "कितना दूध डालना है", "दूध डाल दूँ" |

**Fix.** One new function, `_is_question`, used where the current question check is. A line counts as a question if any of these holds:

1. **Existing rule:** it ends with `?` or starts or ends with "kya".
2. **English opener:**
   - `should`, `shall`, `does`, `did`;
   - `do`, `can`, `could`, `may` or `will` followed by I, we or you;
   - `is it`, `are we`, `are you`;
   - `how much`, `how many`, `how long`, `how do`, `how should`;
   - `what`, `which`, `where`, `why`.
3. **"Shall I" form at the end:** doon, dun, daalun, karun, दूँ, डालूँ, करूँ ("Ghee daal doon").
4. **Hindi question word plus a modal ending:** kab, kitna, kaise, kaun, kahan, kyun and their Devanagari forms, **and** the line ends in hai, hain, chahiye, है, हैं or चाहिए ("Doodh kab daalna hai").

**Deliberately excluded,** so Hinglish statements still record:

| Word | Why it can't open a question | Example statement |
|---|---|---|
| "do" alone | means two | "Do chamach ghee daala" |
| "is" | means this | "Is mein doodh daalo" |
| "are" | an interjection | — |
| "can" alone | a container | "Can bhar ke doodh daala" |
| "when" | opens English cue statements, like jab … tab | — |

A Hindi question word without a modal ending is not treated as a question, so statements of fact keep their current behaviour.

**Tests** (new file; no existing fixture or expected result changed). The file has 44 tests:

| Group | Tests | What they check |
|---|---|---|
| Questions | 26 | Hinglish, Hindi and English, with and without "?", including the milk and onion examples and a cooking-step question ("Gajar bhun gayi kya", "Should I fry the carrots"). Each must change nothing |
| Statements | 11 | Real statements still record, with the right phase: "Doodh daal diya.", "Ab doodh daalo.", "Do chamach ghee daala.", "Is mein doodh daalo.", "Can bhar ke doodh daala.", "Jitna chahiye utna doodh daalo.", "Gajar bhun gayi.", "दो चम्मच घी डाला।", "I added two spoons of ghee.", "Now add the milk.", "I will add milk later." (planned) |
| English no-change | 5 | Negation, past negation, hypothetical, reported question, another cook |
| Stub agent | 2 | An agent `add` on a line the rules cannot read ("Put in the milk.") is held (`missing_guard`); an agent that misreads "Should I add more ghee" as an addition is refused (`guard_disagreement`) |

**Patch:** `docs/qa/proposals/english-questions.patch`. `git apply` on a fresh export of `main` `cbbfb3c` gives files identical to the tested copy.

**Results (Sachi's laptop, Python 3.13.0, temporary copies of `main`):**

| Run | Result |
|---|---|
| New tests on **unpatched** `main` | **16 failed**, 28 passed: the 15 questions above plus the agent-agreement case |
| New tests with the fix | **44 passed** |
| Full suite with the fix | **278 passed** (234 + 44) |
| `ruff check .` / `mypy server` + new test file | clean / clean |
| `scripts/evaluate.py` (23 owner cases, rules) before and after | identical: 21 correct, 2 clarified, 0 wrong writes |
| 64 earlier probe lines before and after | only change: "Should I add more ghee" now records nothing |

**Impact and risk.**
- **What changes:** the new check runs only after the dish-name check and before any write.
- **Scope:** it can only turn a would-be write into "no change"; it can never add or correct anything.
- **Worst case:** a real statement that opens with one of the listed words is held instead of recorded. That is safe, and shows as "missed".
- **Not affected:** answers to a pending cue question, which are read earlier.

## P2. Stale `test_dedupe.py` references

Deduplication is tested in `tests/test_store.py` (`test_add_utterance_dedupes_segment_key`) and `tests/test_pipeline.py` (`test_duplicate_delivery_writes_once`). On `main`, `pytest tests/test_store.py tests/test_pipeline.py -k "dedupe or duplicate"` → **2 passed**.

| File | Now | Proposed |
|---|---|---|
| `PLAN.md` line 98 (T22) | `` `test_cue.py`, `test_dedupe.py` `` | `` `test_cue.py`, `test_store.py` and `test_pipeline.py` (dedupe) `` |
| `PLAN.md` line 103 (T03) | `` `test_cue.py`, `test_dedupe.py` `` | same as above |
| `TEAM.md` line 48 (T03) | `` `test_cue.py`, `test_dedupe.py` pass `` | `` `test_cue.py`, `test_store.py` and `test_pipeline.py` (dedupe) pass `` |
| `WORKFLOWS.md` line 9 | `tests/  test_reducer.py, test_cue.py, test_dedupe.py, test_halwa.py` | `tests/  test_reducer.py, test_cue.py, test_store.py, test_pipeline.py, test_halwa.py` |

`AGENTS.md` is correct on `main` (`tests/test_halwa.py` exists; 1 passed).

## P3. Clip language in `WORKFLOWS.md` § 3

**Now:** "Live smoke test: the 12 clips in `references/contracts/cases.json` (Hindi, English, mixed, fan noise, self-corrections, true "dahi", negation, future intent)."

**Proposed:** "Live smoke test: the 12 clips of the `references/contracts/cases.json` smoke lines (Hinglish; self-corrections, a split correction, true "dahi", negation, future intent, and one with kitchen noise). English input is covered by text tests."

**Evidence:**
- T12 records the 12 clips "from `references/contracts/cases.json`";
- `scripts/evaluate.py` maps `01.wav`–`12.wav` to those 12 lines;
- all 12 are Hinglish.

## How these would land

Once Mridul authorizes:
1. Claude or Codex applies P1, with P2 and P3, on a `w/...` branch from `main` and opens a PR.
2. Mridul merges after the gates pass (`TEAM.md` § How we sync).

Sachi does not push to these files.
