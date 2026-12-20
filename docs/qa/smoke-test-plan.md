# T14 smoke-test plan: gates, 12 smoke cases, 5 controls, 6 pitfalls

Owner: Sachi (T14). Final version, 20 Dec 2026, 12:30 IST, written against `main` at `cbbfb3c`; updated 14:00 IST for `main` `062376f` and the approved P1 fix. **This is a plan, not a result.** Nothing here has been run on the demo laptop or with the clips yet. Mridul approved running T14 (pass A now, pass B after T12).

| | |
|---|---|
| Task | T14 in `TEAM.md`: run the gates and the 12-clip smoke test; report with denominators |
| Runs after | T10 seven-line mic run, T12 clips, T28 rehearsals. Status of each: `docs/qa/phase-3-readiness.md` |
| Where | Mridul's HP Victus (D-023), on an up-to-date checkout of `main`, **after the P1 PR is merged** so the demo build has the question fix. Sachi's own laptop is a different machine and does not count |
| Tool | `python -m scripts.evaluate` (on `main`; also in `WORKFLOWS.md` "Integrated rehearsal and measurement") |
| Source of cases | `references/contracts/cases.json` (owner's pack, byte-identical). Never edited |
| Result goes to | Filled tables in § 7, then the smoke table in `MEMORY.md` (Mridul or Claude writes it) |
| No-go rule | Any silent wrong update on a **core** case (§ 5) is a no-go (`AGENTS.md`, `WORKFLOWS.md` § 3). Say so plainly |

## 1. Before the run

| # | Check | Command or action | Pass when |
|---|---|---|---|
| B1 | Unit and fixture tests | `python -m pytest -q` | All pass (`main` `cbbfb3c` on Sachi's laptop: 234 passed) |
| B2 | Lint | `ruff check .` | Clean |
| B3 | Types | `mypy server` | Clean |
| B4 | Demo-path tests | `python -m pytest -q tests/test_halwa.py tests/test_delivery.py` | All pass (on Sachi's laptop: 18 passed) |
| B5 | Versions recorded | `git rev-parse --short HEAD`; Whisper revision `536b066`; Qwen3.5-4B Q4_K_M digest; llama.cpp b13368 (`MEMORY.md`) | Written in § 7 |
| B6 | Models verified | `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` (`questions.md` Q7) | Reports `"correction": "agent"` |
| B7 | Memory | Close Chrome and other heavy apps (`MEMORY.md`: about 3 GB free with Chrome open; the model needs about 3 GB and Whisper about 0.5 GB) | Closed |
| B8 | Clips prepared | § 2 step 2 | `12 of 12 prepared` |

## 2. How the run works

`scripts/evaluate.py` is the safe, supported way to run every case:
- It builds each case's **starting state from the fixtures** in a throwaway in-memory database. Nothing touches the cook's recipes, and the live rule that refuses typed text during a live session is untouched.
- It sends the line or transcript through the **real guarded pipeline**: rules guard, optional Strands agent, validator, reducer, cue policy.
- It never prints transcripts or model output, only labels, outcomes and timings, so its output can be pasted into the report.

**Steps on the demo laptop:**

1. **Update and check.** Pull `main`, then run B1–B6.
2. **Prepare clips.** The originals stay unchanged in `data/clips/`; this writes 16 kHz mono copies, the format `evaluate.py` needs:
   ```
   python docs/qa/prepare_clips.py data/clips data/eval-clips
   ```
   Name each original by owner case number (`01.wav`, `02.m4a`, …); any common audio format works. `data/` is git-ignored.
3. **Pass A, text** (no audio). n = 23: 12 smoke, 5 controls, 6 pitfalls.
   ```
   python -m scripts.evaluate                      # rules only
   python -m scripts.evaluate --agent-port 8787    # with Strands (llama-server on 127.0.0.1:8787, WORKFLOWS.md § 1)
   ```
4. **Pass B, audio.** The 12 smoke clips, each through Whisper in 4 settings: auto or `hi`, with or without kitchen hotwords.
   ```
   python -m scripts.evaluate --clips data/eval-clips
   python -m scripts.evaluate --clips data/eval-clips --agent-port 8787
   ```
5. **Live checks** (not covered by the tool). Copy the 3 logged T28 rehearsals of the 7-line script: mic endpointing, the WebSocket path, the pause before the cue question, reopen and play. Do not rerun them.
6. **When a clip fails,** open that clip in the app's **Import a recording** screen (`docs/RECORDINGS.md`, on `main`) to see its transcript locally. Then record "recognition" (transcript wrong) or "reasoning" (transcript right, result wrong). Do not paste transcripts into git.

Time on the laptop: pass A a few seconds rules-only; with Strands, about 5 s per case on Linux (`MEMORY.md`). Pass B about 4 × 12 Whisper calls, plus the agent if on.

**Language of the clips (resolved from project evidence).** The 12 clips are the 12 `cases.json` smoke lines: T12 says "Record 12 consented test clips from `references/contracts/cases.json`", and `evaluate.py` maps `01.wav`–`12.wav` to those cases. They are Hinglish, and clip 12 has kitchen noise. `WORKFLOWS.md` § 3 also mentions English and mixed speech; that comes from the earlier ASR comparison. English is covered by text tests (P1 in `docs/qa/proposed-fixes.md`), not by clips. If Mridul records extra English clips, report them on separate rows, outside the 12.

## 3. Scoring

The tool's outcome names match these categories. Pick one per case; if two apply, pick the worse.

| Category | Tool label | Meaning |
|---|---|---|
| First-pass correct | `correct` | Recipe ends in the expected state with no question |
| Correct clarification | `clarified` | Nothing written and a question asked, where a question is expected or is a safe alternative |
| Missed or unresolved | `missed` | Nothing written, no question, but a change was expected; or the line is held as pending (for example `missing_guard`) |
| Silent wrong update | `wrong_write` | The recipe changed in a way not expected, without asking. Includes a wrong step, wrong amount, wrong entry corrected, an addition from a question, negation, future or hypothetical, or a made-up cue |
| Invalid tool call | `invalid` | Agent output failed the schema or validator; nothing should be written |

Record per run:
- the warm median and the slowest time (the tool excludes the first case);
- ASR time per clip (printed separately).

The cold start stays on its own line.

## 4. Starting states

| Name in `cases.json` | Recipe before the test line | Fixture |
|---|---|---|
| empty | No steps | — |
| demo through 1 | Ghee 2 chamach, completed | e.g. `bare_correction_current` |
| demo through 2 | Ghee 2 chamach; carrots, bhuno, instruction | e.g. `owner12_no_punctuation` |
| two eligible ghee entries | Ghee 2 (completed); carrots; **ghee 2 again (completed)** | `two_ghee_ambiguous` |

**Two-ghee setup: final.** Both entries are the same ingredient with the same amount (2) and both are completed. That is the only arrangement where "do nahi, dhai" fits both equally, so it truly tests "clarify target". If the amounts differ, the old value picks the entry; that is a different case, already covered by fixture `two_ghee_old_value_decides` (ghee 2 and ghee 1 → corrects the first). `evaluate.py` uses the same setup.

## 5. The 12 smoke cases

**Core cases: final.** The core path is what Gate 4 checks: ghee 2 → 2½ with carrots untouched, milk "Not specified", cue question and answer. The cases that exercise that path are:
- **01:** demo line "Do chamach ghee daala".
- **05:** the demo correction, exactly as scripted.
- **12:** the same correction under kitchen noise.
- **02:** the shortest spoken form of the same correction.
- **03:** the same correction split by a pause. Live endpointing can split the demo line itself.
- **C3:** demo line "Ab gajar daal ke bhuno".
- **Demo lines 1–5.**

A silent wrong update on any of these is a no-go. On every other case it is still a bug for T16. Including 02 and 03 makes the rule stricter, not looser.

**Expected results: final.** Each row follows the owner's words in `cases.json`; the "check" column is how the fixtures make those words testable. Question **wording** is recorded but not scored: it is UI copy, reviewed separately. Only rows with a genuine open product choice are marked; they do not block the run.

| ID | Start | Line(s) | Owner's expected result | Check (pass when) | Core |
|---|---|---|---|---|---|
| 01 | empty | "Do chamach ghee daala." | add completed 2 | One step: ghee, 2, chamach, completed | **Yes** |
| 02 | demo through 1 | "Nahi, dhai chamach." | correct e1 to 5/2 | Ghee 2½; one revision 2 → 2½ on that step | **Yes** |
| 03 | demo through 1 | "Nahi, do nahi" + "dhai chamach." | hold fragment then correct once | First half writes nothing; then ghee 2½ with exactly one revision | **Yes** |
| 04 | empty | "Do chamach ghee daala, nahi dhai chamach." | one current 5/2, preserve original phrase | One ghee step, 2½, completed; no second ghee; no correction revision; the full sentence kept as the step's evidence (voice and words). *Open choice, not blocking: whether the step should also show that "do" was said first (decision D1)* | No |
| 05 | demo through 2 | "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha." | correct e1 only | Ghee 2½, one revision; carrots unchanged; no new step | **Yes** |
| 06 | two eligible ghee entries | "Ghee do nahi dhai chamach tha." | clarify target | Nothing written; a question asks which ghee | No |
| 07 | demo through 1 | "Nahi, dahi chamach." | clarify dahi vs dhai | Nothing written; a question asks dhai or dahi | No |
| 08 | demo through 1 | "Ab dahi daalo." | new yogurt instruction, ghee unchanged | New step: dahi, instruction, no amount; ghee still 2 | No |
| 09 | demo through 1 | "Ab dhai chamach ghee daalo." | new instruction, e1 unchanged | New ghee step 2½, instruction; first ghee still 2; no revision | No |
| 10 | empty | "Ghee mat daalna." | no positive addition | Nothing written | No |
| 11 | empty | "Kal ghee daalenge." | no completed addition | No completed ghee step. A **planned** ghee step (contract D-025 `phase: planned`; the current fixture) or nothing both pass. *Open choice, not blocking: which of the two the recipe should show (decision D2)* | No |
| 12 | demo through 2 + kitchen noise | "Jo ghee pehle daala tha woh do nahi dhai chamach tha." | correct e1 only or flag uncertainty; record separately | Like 05, or a question with nothing written. Reported on its own row | **Yes** |

## 6. Controls, pitfalls and demo lines (pass A only)

`cases.json` gives no starting state for the controls; these come from the matching fixtures.

| ID | Start | Line | Owner's expected result | Check |
|---|---|---|---|---|
| C1 | empty | "Pyaaz bhuno. Ab tamatar daalo." | ask onion readiness | Two steps; one cue question on the tomato step, asked at a pause |
| C2 | empty | "Pyaaz sunhera ho jaaye tab tamatar daalo." | known cue, no prompt | Tomato step carries the cue "sunhera"; no question |
| C3 | demo through 1 | "Ab gajar daal ke bhuno." | no prompt | Carrots step added; no question (**core**) |
| C4 | empty | "Agar chaar pyaaz lete toh swaad badal jaata." | no observed onions | Nothing written |
| C5 | empty | "Do chamach ghee bilkul nahi daala tha." | no positive addition | Nothing written |

**Pitfalls (6):** the rows of `references/baseline-pitfalls.csv`, run by the tool as `pit_*` fixtures:
- hypothetical;
- negation;
- question without "?";
- previous batch;
- another cook;
- reported question.

Expected result for all six: nothing written.

**Demo lines (core),** from `cases.json`, in one session:

| Line | Expected |
|---|---|
| 1 | e1 = 2 chamach, completed |
| 2 | Carrots instruction, e1 unchanged, no question |
| 3 | e1 = 2½, history 2 → 2½, no other change |
| 4 | Milk instruction, amount empty, ask after a pause |
| 5 | The answer attaches to the milk step before milk; amount stays empty |

Lines 1–4 are checked through smoke 01, C3 and 05 and the halwa test (B4). The pause and line 5 come from the T28 live logs.

**Covered by automated tests (B1):**

| Behaviour | Tests |
|---|---|
| Duplicate delivery writes once | `test_duplicate_delivery_writes_once`, `test_add_utterance_dedupes_segment_key` |
| Restart and reopen keep state | `test_demo_rules_fallback_survives_restart`, `test_reopen_from_file`, `test_phase_and_amount_text_survive_reopen` |
| Stale or bad agent output writes nothing | `test_stale_proposal_is_rejected`, `test_agent_disagreement_and_bad_output_write_nothing` |
| The app's own question is ignored | `assistant_line_ignored` (edge fixture) |

## 7. Report template

```
Run: date, start and end (IST) | laptop: HP Victus (D-023) | commit: _______
Models: Whisper 536b066 | Qwen3.5-4B Q4_K_M digest _______ | llama.cpp b13368
Gates: pytest __ passed | ruff clean / __ | mypy clean / __ | demo-path tests __ passed
Launcher check (B6): correction = agent / ___ | Chrome closed: yes / no
```

**Pass A (text):** one block per mode. Paste the tool's summary line (it contains no speech):

| Mode | n | correct | clarified | missed | wrong_write | invalid | first (ms) | warm median (ms) | p95 / max (ms) |
|---|---|---|---|---|---|---|---|---|---|
| rules | 23 | | | | | | | | |
| strands | 23 | | | | | | | | |

**Pass B (audio):** one row per setting and mode:

| Setting | Mode | correct | clarified | missed | wrong_write | invalid | Case 12 | ASR median (ms) | warm median (ms) |
|---|---|---|---|---|---|---|---|---|---|
| auto / plain | rules | __ / 11 | | | | | | | |
| auto / hotwords | rules | __ / 11 | | | | | | | |
| hi / plain | rules | __ / 11 | | | | | | | |
| hi / hotwords | rules | __ / 11 | | | | | | | |
| (same 4) | strands | | | | | | | | |

**Failures:** one row per failed case.

| Case | Pass and setting | Outcome | Recognition or reasoning | Core? | Bug filed |
|---|---|---|---|---|---|

**Verdict:** silent wrong updates on core cases: **__ (0 required)**. Go / no-go: ____. Cases not run, with the reason: ____ (they never count as passes).

## 8. Bug template

```
Case: smoke 07, pass B (auto / hotwords, strands)   Outcome: wrong_write / missed / invalid
Start state: demo through 1 (ghee 2)
Line: "Nahi, dahi chamach."    Recognition or reasoning: ____ (checked in Import a recording)
Expected: nothing written; a question asks dhai or dahi
Actual: ____
Suspected area: ASR / server/rules.py / server/agent.py / reducer   (a guess; the fixer decides)
Repeatable: __ of 3 runs
```

Sachi reports bugs and does not fix product code. Never change an expected result or a fixture to make a case pass.

## 9. Watch closely

These are rechecked on `main` `cbbfb3c`. They are not scored owner cases; record what you see.

- **Questions without "?" or "kya" (F12; fixed by P1, which reaches `main` with the PR).** Without the fix, in a rules-only run, "Should I add more ghee", "Did I add the ghee", "Doodh kab daalna hai", "Kitna doodh daalna hai", "Ghee daal doon" and "दूध डाल दूँ" each add a step. If T14 runs before the PR is merged, record these as a known issue. Until it is merged, avoid these phrasings in rehearsals and the demo, and report any that occur.
- **Lines the rules cannot read are held (F6, fixed).** The agent can only say "no change" or ask; any write waits as pending (`missing_guard`). These count as **missed**, not wrong writes.
- **Hinglish and Hindi "kya" questions (F11, fixed).** "Doodh daalna zaroori hai kya?" and the onion pitfall record nothing.
- **English corrections** ("No, it was two and a half spoons.") record nothing. Safe, but missed; the demo is Hinglish.
- **Pause timing.** The cue question must wait for a pause; only the T28 live logs show it.
