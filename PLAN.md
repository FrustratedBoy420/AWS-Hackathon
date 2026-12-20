# PLAN.md: the phased plan from now to submission

Sunday 20 Dec 2026. All times are IST. Plan written at 01:40. Team submit target **21:00**. The organiser cutoff is midnight.

## 0. How to use this plan

- **PLAN.md is the plan.** It holds the phases, the gates, the dependencies, and which Claude model suits each task.
- **TEAM.md is the live status board.** It holds the same task IDs (T01–T33) with owner, due time and status. When you start or finish a task, change its row in TEAM.md only.
- Change PLAN.md only when the plan itself changes: a new task, a moved time or a cut. Log the reason in the iteration log in `DECISIONS.md`.
- A phase ends when its gate passes or when its deadline arrives, whichever comes first. At the deadline, apply that phase's cut list. Do not push the next phase back.
- New tasks get the next free ID (T34 and up) in both files.
- Rules, gates and code standards are in `AGENTS.md`. Commands are in `WORKFLOWS.md`. Measured numbers go in `MEMORY.md`.

## 1. People

| Person | Role today | Tasks |
|---|---|---|
| **Mridul** (owner) | Culinary review, records the test clips and the replay WAV, merges PRs, answers scope questions. Only Mridul merges, makes the repo public, uploads the video and submits. | T12, T13, T19, T25, T26, T28 (with Claude) |
| **Varun** | Speech and the Strands agent | T07, T08, T09, T24, T10 and T16 with Claude |
| **Sachi** | Screens and copy, QA, usability check, video | T11, T14, T15, T17, T18 check |
| **Claude** | The Claude Code agent on Mridul's laptop. Core logic, server, wiring, README draft. Works on `w/claude/...` branches and opens PRs. Never merges, spends money, makes the repo public or submits. | T02–T06, T20–T23, T27, T29–T32, T10, T16, T18 draft |

The demo laptop is Mridul's (D-023). The local model and Whisper run there. Varun can develop on his own laptop with `scripts/fetch_models.py`, but numbers for the README and the video come only from the demo laptop.

## 2. Which Claude model for which task

These are the **coding assistants the team uses in Claude Code**. They are not part of Miraaz. The app's runtime model is the local Qwen3.5-4B, served by llama.cpp and called through AWS Strands Agents (D-015). No Claude model and no Claude API call runs inside Miraaz.

| Model | ID | Use it for |
|---|---|---|
| **Opus** | `claude-opus-5-5` | Design and judgment: architecture, the Proposal contract, reducer and correction semantics, Hinglish negation and intent edge cases, cue-question rules, concurrency and dedupe, debugging hard live failures, docs review, and the final honesty review of README and video claims. |
| **Sonnet** | `claude-sonnet-5-5` | Most implementation: the FastAPI server and WebSocket, AudioWorklet mic capture, faster-whisper integration, the Strands agent module, UI screens, writing tests, drafting the README. |
| **Haiku** | `claude-haiku-5-5` | Mechanical, high-volume work: lint and format fixes, renames, fixture variants from a template, running gates and summarising the output, status updates in TEAM.md and MEMORY.md, checklist checks. |

### When to move a task up or down

Move **up to Opus** when:
- the change decides recipe state: reducer, correction target, negation or intent, cue eligibility, dedupe, revisions;
- a Sonnet attempt fails the same test twice, or a live failure has no clear cause after 15 minutes;
- the output becomes a public claim (README, submission text, video captions);
- a fixture's expected state is in doubt. Then also ask Mridul.

Move **down to Sonnet** when the design is written down (contract, failing test) and the job is to make the tests pass inside one module, or to build UI and server plumbing from a clear spec.

Move **down to Haiku** when a command or a diff can check the result: lint, renames, running gates, filling result tables, status rows, fixture variants whose expected states are copied unchanged.

Never use Haiku for reducer or rules logic, expected states, the honesty review, or a privacy or secrets decision. Opus is the slowest, so do not spend it on mechanical loops.

### How to choose the model in Claude Code

- For the whole session: type `/model opus`, `/model sonnet` or `/model haiku`.
- For a subagent: the `model:` field in its frontmatter. The role files in `.claude/agents/` now set defaults: `miraaz-architect` opus, `miraaz-developer` sonnet, `miraaz-design` sonnet, `miraaz-qa` haiku, `miraaz-release` sonnet.
- Claude on Mridul's laptop is one session, but it can run subagents in parallel, each in its own worktree. Example: a Sonnet subagent starts T04 at 05:00 while Opus finishes T03.

## 3. Phases

| Phase | Time (IST) | Goal | Gate |
|---|---|---|---|
| 0 | 01:30–03:00 | Setup and pre-coding | Runtime chosen, smoke numbers in MEMORY.md, baseline imported, plan merged |
| 1 | 03:00–06:00 | Core logic with no model | `pytest` green on halwa, edge, cue and dedupe fixtures, no model |
| 2 | 05:00–07:30 | Server and web UI in replay mode | Labelled replay updates the browser live; reopen works |
| 3 | 06:00–09:00 | Live speech and the Strands agent | Real Strands proposal for line 5 validated and shown; mic finals reach the server |
| 4 | 09:00–10:00 | End-to-end live pass | The 7-line script passes on the mic on the demo laptop |
| 5 | 10:00–13:30 | QA, 12-clip smoke, usability, fixes | Zero silent wrong updates on the core path; feature freeze at 13:30 |
| 6 | 13:30–16:00 | Video | First take 14:00; final cut 16:00, under 3:00, labelled |
| 7 | 16:00–21:00 | README, clean checkout, publication, submission | Submitted, confirmation saved |

Phases 1–3 overlap on purpose. Varun's speech track (T07) and Sachi's screens (T11) start now and do not wait for the reducer.

Task tables below use these columns: ID, task, owner, Claude model, why that model, depends on, exit check.

### Phase 0 — Setup and pre-coding (01:30–03:00)

**Goal.** Pick the local runtime and prove that Strands, the local model and Whisper run on the demo laptop. Bring the baseline into the repo. Fix contradictions in the docs. Agree this plan.
**Entry.** T01 merged. The `.venv` imports cleanly.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T01 | Workspace brain: AGENTS, MEMORY, DECISIONS, WORKFLOWS, TEAM, references, roles, venv | Claude | Opus | Done. Judgment about rules and structure. | none | Merged |
| T05 | Choose the runtime (D-015). Download llama.cpp, Qwen3.5-4B and Whisper small with digest checks. Strands smoke tests `scripts/smoke_llm.py` and `scripts/smoke_asr.py` | Claude | Opus | The choice weighs honesty and risk, not just code | T01 | Real Strands output and timings in MEMORY.md; server stopped |
| T06 | Import the baseline into `baseline/` after a secrets check. Run its tests | Claude | Opus | Done with the review. Haiku would do for a plain copy, not for the exclusion judgment | none | `baseline/` committed; pass and fail counts in MEMORY.md |
| T20 | Docs review (`docs/REVIEW-2026-12-20.md`), PLAN.md, decisions D-015 to D-024 | Claude | Opus | Docs review is judgment-heavy | T01 | Mridul merges the PR |

**Gate 0 (03:00).** MEMORY.md has the smoke numbers. `baseline/` is in the PR with honest test counts. Mridul has merged, or at least read, PLAN.md and TEAM.md.
**Risks.** The 2.7 GB model download at about 1 MB/s. Only about 2.3 GB of RAM was free during setup. The Strands structured-output path might misbehave with the local model.
**Cut if late.** Phase 1 needs no model. If the LLM smoke test is not done by 03:00, start Phase 1 anyway and finish T05 in Phase 3.

### Phase 1 — Core logic with no model (03:00–06:00)

> **Status 01:55:** the core slice is in PR #5 (branch `w/claude/core`, not merged): contract v2 (T21), reducer, rules and pipeline (T02), store and cue policy (T03), lexicon (T33), app and web (T04). 99 tests pass; ruff and mypy are clean. No agent or ASR is wired yet; the pipeline runs the labelled rules fallback. See DECISIONS.md D-025.

**Goal.** A pure, tested core: Proposal contract, reducer, rules guard, SQLite store, dedupe and cue policy. Fixtures replay one event at a time.
**Entry.** Gate 0. `references/contracts/` present.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T21 | Freeze the Proposal contract (D-018) as `server/proposal.py`, the agent's context bundle (allowed IDs, current step, candidates, open question) and the system prompt. Map baseline functions to modules | Claude | Opus | The contract and the prompt decide every later behaviour | T20, T06 | Contract merged; DECISIONS.md row updated |
| T22 | Fixtures and failing tests from `references/contracts/cases.json`, the freeze lines and `baseline-pitfalls.csv`: `fixtures/halwa.json`, `fixtures/edge.json`, `tests/test_halwa.py`, `test_reducer.py`, `test_cue.py`, `test_store.py` and `test_pipeline.py` (dedupe) | Claude | Sonnet | Writing tests from a written contract | T21 | Tests exist and fail for the right reason |
| T23 | Fixture spelling variants: Devanagari, Latin spellings, no punctuation, lower-case ASR style. Expected states copied unchanged | Claude (subagent) | Haiku | Mechanical, checked by diff | T22 | Variants added; expected states identical |
| T33 | Lexicon `server/lexicon.py`: number words, units, food and action aliases, negation and intent words (docs/INTERFACES.md calls it T20) | Claude | Opus | Word tables decide negation and quantities, so mistakes cause silent wrong updates | T21 | Lexicon tests pass |
| T02 | New reducer on the freeze data shape (steps, entries, append-only events) plus the rules guard. Reuse baseline `evidence.py` number words, negation and question checks | Claude | Opus | Correction targeting and negation are where silent wrong updates come from | T21, T22 | `test_reducer.py`, `test_halwa.py` pass with no model: ghee 2 → 2½ with one revision, carrots untouched, "Ab dhai chamach ghee daalo" is a new instruction, negation and future intent add nothing, 2 → 2½ → 2 appends |
| T13 | Culinary review of fixture expectations, question wording and the cue answer | Mridul | Opus (prepares the questions) | Owner decides; Opus lists the exact distinctions to check | T22 | Approved or changed in DECISIONS.md |
| T03 | SQLite store (WAL, one writer, events and materialized rows in one transaction), dedupe by stable final ID, cue policy with control fixtures, reopen | Claude | Opus | Concurrency, dedupe and cue rules | T02 | `test_cue.py`, `test_store.py` and `test_pipeline.py` (dedupe) pass; restart and reopen keep state and history |
| T07 | Live ASR (starts now): AudioWorklet 16 kHz PCM16 in 512-sample frames → WebSocket → Silero ONNX endpointing (about 480 ms trailing silence, 160 ms pre-roll) → faster-whisper small INT8. Partials shown separately. Kitchen words in `hotwords` | Varun | Sonnet | AudioWorklet and faster-whisper integration from a clear spec | T01 | Finals with IDs and sample ranges reach a test endpoint; a test shows capture continues while ASR is slow |
| T11 | Screens and copy (starts now): consent, recording state, question card with Confirm and Skip, recipe with history and play button, Strands trace panel | Sachi | Sonnet | UI from the PRD-style spec in the freeze and design page | T01 | Static mock in `web/` reviewed by Mridul; 44 px targets, visible focus, state in text |
| T12 | Record the 12 consented smoke clips from `references/contracts/cases.json`, one speaker, unchanged WAVs | Mridul | none (human task) | — | none | 12 WAVs in `data/clips/` (never in git); list in MEMORY.md |

**Gate 1 (06:00, check-in).** `python -m pytest -q`, `ruff check .` and `mypy server` pass. The halwa fixture, edge cases, cue controls, duplicate delivery and reopen all pass with no ASR and no model.
**Risks.** Disagreement on semantics (named correction versus new instruction, two ghee entries). Opus time. Mridul is busy recording clips.
**Cut if late.** Keep the 7-line fixture, negation, future intent, duplicate delivery and reopen. Move two-entry clarify, fragment joining ("do nahi…" held) and the onion-to-tomato control to Phase 5. If the cue controls are cut, do not claim a general cue rule in the README or video.

### Phase 2 — Server and web UI in replay mode (05:00–07:30)

**Goal.** The browser shows the recipe changing as a labelled replay feeds final utterances through the real reducer and store.
**Entry.** T21 merged (interface). T03 can still be finishing.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T04 | FastAPI app, one WebSocket per session (D-024), replay mode, plain web recipe view with history and `decided_by` (agent or rules). Inference in an executor | Claude | Sonnet | Server plumbing from a clear spec | T21, T03 | Replay of the halwa fixture updates the browser live, labelled "Replay"; restart and reopen work |
| T11 | Screens wired to the WebSocket events (continued) | Sachi | Sonnet | UI implementation | T04 | Consent, live card, question card and history work in replay |
| T32 | Pin exact versions after the green smoke (D-013): `requirements.txt`, llama.cpp build, model digest, Whisper revision | Claude (subagent) | Haiku | Mechanical, checked by `pip freeze` | T05 | Pinned file merged; MEMORY.md lists versions |

**Gate 2 (07:30).** Labelled replay updates the browser live. Reopen after a server restart shows the same state and history. The event loop never blocks.
**Risks.** Blocking calls on the event loop. Clip storage paths. UI churn.
**Cut if late.** No delete button in the UI (keep the API). No animations. Text-only consent path tested later.

### Phase 3 — Live speech and the Strands agent (06:00–09:00)

**Goal.** Real speech becomes final utterances. A real Strands turn proposes each operation. The validator accepts or rejects it, and the UI shows both.
**Entry.** T05 done (runtime works). T21 contract merged.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T09 | `server/agent.py`: Strands `Agent` with `LlamaCppModel`, schema-constrained Proposal (D-016), the T21 context bundle, timeout and one retry, then pending. Store the raw proposal for the trace view | Varun | Sonnet | The Strands module, from a fixed contract | T05, T21 | For line 5 the real Strands proposal is accepted by the validator and shown beside the reducer decision |
| T24 | Agent text eval: the 12 smoke transcripts, 5 controls and 6 pitfalls through the real agent plus validator. Count first-pass correct, correct clarification, missed, silent wrong update, invalid output; warm median and slowest latency | Varun | Sonnet | Writes and runs a small harness | T09, T22 | Table in MEMORY.md with denominators |
| T07 | Live ASR (finish) | Varun | Sonnet | As above | T01 | As above; hotwords on and off tried on 3 clips |
| T31 | Labelled audio-replay fallback: Mridul records the 7 demo lines once (consented WAV in `data/`, never in git). Replay mode feeds it through the real ASR and agent at 1× | Claude | Sonnet | Reuses the capture interface | T04, T07 | Replay of the WAV through the real pipeline reaches the reducer, labelled "Prerecorded audio replay" |
| T25 | Record the exact rules line that allows local Strands as AWS use; recheck form fields and deadline | Mridul | Haiku (summarises the page) | Reading and quoting a page | none | Quote in MEMORY.md by 10:00 |

**Gate 3 (09:00).** The real Strands proposal for line 5 is validated and displayed with the reducer decision. Live mic finals reach the server. The T24 table exists. The replay WAV runs through the real pipeline.
**Risks.** Whisper misses "dhai" (all four synthetic ghee corrections failed in the baseline). Agent latency on CPU. A valid JSON proposal with the wrong target. Memory pressure with both models loaded.
**Cut if late, in this order (fallback ladder, freeze).** (1) Trim the agent context but keep named targets. (2) With Mridul's approval (Q-7), try the 31 MB llama.cpp Vulkan build to use the RTX 2050. (3) Narrow Strands to the cue question only, rules handle corrections, and say exactly that in the README and video. (4) Labelled audio replay (T31) if live capture is the blocker.

### Phase 4 — End-to-end live pass (09:00–10:00)

**Goal.** The 7-line script works live, on the mic, on the demo laptop.
**Entry.** Gates 2 and 3.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T10 | Wire the live path: mic → ASR → agent and rules guard → reducer → UI, plus the pause timer for the cue question | Claude + Varun | Sonnet | Wiring known parts; move to Opus if a failure has no clear cause in 15 minutes | T04, T07, T09, T11 | 7-line script passes on the mic |
| T28 | Rehearse the 7-line script 3 times; log stage timings | Mridul + Claude | Haiku | Logging and tallying; move to Opus on a failure | T10 | 3 runs logged; failures filed |

**Gate 4 (10:00, check-in).** Ghee 2 → 2½ with carrots untouched, milk amount "Not specified", one cue question at a pause, the cook's answer attached, reopen and play work, zero silent wrong updates.
**Risks.** Pause-timer timing. Browser mic permission. Speech overlap with the question.
**Cut if late.** At 10:00 Mridul picks a fallback rung. Record the video with labelled audio replay (T31) if live still fails, and keep fixing live until 13:30.

### Phase 5 — QA, 12-clip smoke, usability, fixes (10:00–13:30)

**Goal.** Measure honestly, then fix the core path.
**Entry.** Gate 4, or the fallback chosen at 10:00.

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T14 | Run the gates and the 12-clip smoke test; report with denominators | Sachi | Haiku | Running and tabulating; move to Opus for any silent-wrong-update root cause | T10, T12, T28 | Smoke table in MEMORY.md; zero silent wrong updates on the core path |
| T27 | Demo laptop readiness: warm-up script (start llama-server, load Whisper, one dummy turn), close memory-heavy apps, network-off check, cold and warm timing per stage | Claude | Sonnet | Small script plus measurement | T10 | Warm-up documented in WORKFLOWS.md § 5; timings in MEMORY.md by 11:00 |
| T08 | ASR comparison on the 12 clips: plain, `hotwords` or `initial_prompt`, forced `hi` versus auto. Ghee correction right or wrong per clip, latency | Varun | Sonnet | Writes a small bench script and reads results | T07, T12 | Table in MEMORY.md; chosen setting recorded in DECISIONS.md |
| T15 | Outsider usability check (someone who has not seen the app) | Sachi | none (human); Haiku keeps the notes template | — | T10 | Notes on where they hesitated |
| T16 | Fix list from T14 and T15 | Claude + Varun | Opus | Hard live failures and core-path bugs | T14, T15 | All core-path bugs closed by 13:30 |
| T26 | Publication decision: which private planning docs stay (Q-5), the `site/` folder, and whether git history needs a clean public repo | Mridul | Opus (lays out the options) | Privacy and history trade-offs | none | Decision in DECISIONS.md by 14:00 |

**Gate 5 (13:30).** Smoke table with denominators. Zero silent wrong updates on the core path. Usability notes taken. Feature freeze: after 13:30 only fixes to the demo path.
**Risks.** The smoke test finds a silent wrong update, which is a no-go: route that case to clarify. No outsider is available.
**Cut if late.** Compare only plain versus hotwords in T08. One usability tester.

### Phase 6 — Video (13:30–16:00)

**Goal.** An honest, under-3:00 video that shows the five judging criteria.
**Entry.** Gate 5. Consent for public audio settled (Q-3).

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T17 | Storyboard (by 12:00), first take 14:00, final cut 16:00, labels and one limitation | Sachi | Sonnet (drafts captions and labels) | Writing short copy from a storyboard | T16, T27, T28 | Video under 3:00, approved by Mridul |
| T28 | Warm-up and a final rehearsal before each take | Mridul + Claude | Haiku | Checklist | T27 | Cold start kept out of the take |

**Gate 6 (16:00).** Final cut approved by Mridul. Correction and screen update in one continuous shot. Label shown: "Scripted test lines, processed live" or "Prerecorded audio replay, processed by Miraaz during this take".
**Risks.** Retakes. The cook's availability. Length.
**Cut if late.** Fewer shots. Use the replay label if the live take fails.

### Phase 7 — README, clean checkout, publication, submission (16:00–21:00)

**Goal.** A public repo whose every claim matches the video, and a submitted entry.
**Entry.** Gate 6 (README drafting can start at 14:00).

| ID | Task | Owner | Model | Why that model | Depends on | Exit check |
|---|---|---|---|---|---|---|
| T18 | README, submission text, AI tools disclosure (ChatGPT for planning; Claude Code with Opus, Sonnet and Haiku for coding), runtime dependencies, credits | Claude draft + Sachi check | Sonnet | Drafting from measured facts | T16, T25 | Draft PR |
| T30 | Clean-checkout run in a new folder: clone, venv, `scripts/fetch_models.py`, tests, start the app | Claude (subagent) | Haiku | Follow the README exactly and report | T18 | Commands and output recorded |
| T29 | Final honesty review of README, submission text and video captions against MEMORY.md | Claude | Opus | Last line of defence against a false claim | T17, T18 | Every claim traced to a measured number or removed |
| T19 | Make the repo public, upload the video (unlisted), check signed out, submit the form | Mridul | Haiku (runs the checklist) | Checklist only; Mridul does every step | T17, T18, T26, T29, T30 | Confirmation saved |

**Gate 7 (21:00).** Milestones: 18:00 README, clean checkout and honesty review done (check-in). 19:00 repo public and video uploaded, checked signed out. 20:00 form submitted. 21:00 latest team target.
**Risks.** Private docs in git history (T26). A clean checkout fails on paths or downloads. YouTube processing time. Unknown form fields.
**Cut if late.** Trim README extras. Never cut honesty labels, the AI disclosure or the privacy check.

## 4. Critical path and dependencies

**Critical path:** T21 → T02 → T03 → T04 → T10 → T28 → T14 → T16 → T17 → T29 → T19. A slip on any of these moves the submission. T07 (live ASR) and T09 (agent) feed T10 and are nearly critical.

```mermaid
graph LR
  T01["T01 Brain"] --> T20["T20 Review + plan"]
  T01 --> T05["T05 Runtime + smoke"]
  T01 --> T06["T06 Baseline import"]
  T01 --> T07["T07 Live ASR"]
  T01 --> T11["T11 Screens + copy"]
  T20 --> T21["T21 Contract"]
  T06 --> T21
  T21 --> T22["T22 Fixtures + tests"]
  T21 --> T33["T33 Lexicon"]
  T33 --> T02
  T22 --> T23["T23 Variants"]
  T22 --> T13["T13 Culinary review"]
  T22 --> T02["T02 Reducer + rules"]
  T02 --> T03["T03 Store, cue, dedupe"]
  T03 --> T04["T04 Server + replay UI"]
  T05 --> T32["T32 Pin versions"]
  T05 --> T09["T09 Strands agent"]
  T21 --> T09
  T09 --> T24["T24 Agent text eval"]
  T04 --> T31["T31 Replay WAV fallback"]
  T07 --> T31
  T04 --> T10["T10 Live wiring"]
  T07 --> T10
  T09 --> T10
  T11 --> T10
  T10 --> T27["T27 Laptop readiness"]
  T10 --> T28["T28 7-line rehearsal"]
  T12["T12 Record clips"] --> T08["T08 ASR comparison"]
  T07 --> T08
  T12 --> T14["T14 QA smoke"]
  T28 --> T14
  T10 --> T15["T15 Usability"]
  T14 --> T16["T16 Fixes"]
  T15 --> T16
  T16 --> T17["T17 Video"]
  T27 --> T17
  T28 --> T17
  T16 --> T18["T18 README"]
  T25["T25 Rules quote"] --> T18
  T17 --> T29["T29 Honesty review"]
  T18 --> T29
  T18 --> T30["T30 Clean checkout"]
  T26["T26 Publication decision"] --> T19["T19 Public + submit"]
  T29 --> T19
  T30 --> T19
  classDef crit fill:#fde2d0,stroke:#9b401e,stroke-width:2px
  classDef done fill:#e3f1e8,stroke:#2f6b4f
  classDef review fill:#e8eef8,stroke:#3a5a8c,stroke-dasharray:4 3
  class T21,T02,T03,T04,T10,T28,T14,T16,T17,T29,T19 crit
  class T01,T06,T20 done
  class T33 review
```

Orange boxes are on the critical path. Green boxes are done. The blue dashed box (T33) is in review. T21, T02, T03 and T04 stay orange because they are on the critical path, but they are also in review in PR #5. T05 is still running: the LLM smoke test is pending.

## 5. Check-ins and handoff notes

Check-ins at **06:00, 10:00, 14:00 and 18:00**, 5 minutes each. They sit on the gates: 06:00 core logic (Gate 1), 10:00 live pass (Gate 4), 14:00 first take, 18:00 README and clean checkout. Each person pastes a handoff note in the team chat, in the TEAM.md format:

```
<name> · <time IST>
Done: T.. (PR link)
Doing: T..
Blocked: T.. needs <what> from <who>
Numbers: <only measured ones, with denominators>
```

If a gate fails, Mridul decides at that check-in which cut or fallback to take, and the decision goes in `DECISIONS.md`.
