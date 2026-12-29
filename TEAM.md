# TEAM.md: who does what, and how we stay in sync

Today is Sunday 20 Dec 2026. Submit target **21:00 IST**. Every person reads this file first, then `PLAN.md` (phases, gates, which Claude model to use), then `AGENTS.md`. Every coding agent reads `AGENTS.md` first.

> Team: **Mridul** (owner), **Sachi Jha** and **Varun**. The handoff docs say "Shreyash"; Varun takes that engineering role.

## Start here (each person, about 15 minutes plus downloads)

```powershell
git clone https://github.com/FrustratedBoy420/AWS-Hackathon.git
cd AWS-Hackathon
git switch main; git pull
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements-dev.txt
python -c "import strands, faster_whisper, fastapi; print('ok')"
python scripts\fetch_models.py whisper   # 0.5 GB; add "llama qwen" for the local LLM (2.8 GB more)
```

Then open Claude Code (or any coding agent) in the repo. It reads `CLAUDE.md`, which loads `AGENTS.md`, so every agent follows the same rules. Tell your agent which role you are: `miraaz-design`, `miraaz-architect`, `miraaz-developer`, `miraaz-qa` or `miraaz-release` (in `.claude/agents/`). Pick the Claude model for your task from the Model column below (`/model opus`, `/model sonnet` or `/model haiku`). The reasons are in PLAN.md § 2.

Versions tested on 20 Dec: Python 3.13, strands-agents 1.70.0, faster-whisper 1.2.1, ctranslate2 4.9.4, fastapi 0.168.3, uvicorn 0.58.0, pydantic 2.14.4, numpy 2.5.5, pytest 9.2.0, ruff 0.17.8, mypy 2.5.0. Local model runtime: llama.cpp b13368 (v1.2.0) CPU build with Qwen3.5-4B Q4_K_M (D-015). Python 3.14 is not tested.

## How we sync

| What | Rule |
|---|---|
| Source of truth | `main` on GitHub. Pull before you start each task. |
| Plan | `PLAN.md`. Same task IDs as the board below. Change PLAN.md only when the plan changes. |
| Branches | `w/<name>/<task>`, for example `w/sachi/t11-consent-screen`. Never push to `main`. |
| Merge | Open a PR. Mridul merges after gates pass. |
| Task board | The table below. Change your own row's status in your PR: todo → doing → review → done. |
| Decisions | Any decision goes in `DECISIONS.md` as a new row. Do not decide in chat only. |
| Facts | A changed fact (a measured number, a new install, a blocker) goes in `MEMORY.md`. |
| Check-ins | 06:00, 10:00, 14:00, 18:00 IST. 5 minutes each. Each person says: done, doing, blocked. They sit on the PLAN.md gates. |
| Blocked | Post in the team chat with the task ID and what you need. If it is a culinary or scope question, tag Mridul. |
| Files you share | Only through git. No secrets, no recordings, no `.venv`, `models/` or `tools/` in commits. |

## Task board

Status: todo, doing, review, done. "Claude" means the Claude Code agent on Mridul's laptop. Ph is the PLAN.md phase. Model is the Claude coding model for the task (not the app's runtime model).

| ID | Task | Owner | Ph | Model | Due (IST) | Depends on | Done when | Status |
|---|---|---|---|---|---|---|---|---|
| T01 | Workspace brain: AGENTS, MEMORY, DECISIONS, WORKFLOWS, TEAM, references, roles, venv | Claude | 0 | opus | 01:30 | none | Files merged, venv imports pass | done |
| T02 | New reducer on the freeze data shape (steps, entries, append-only events) plus the rules guard, reusing baseline `evidence.py` word tables and negation checks | Claude | 1 | opus | 05:00 | T21, T22 | `test_reducer.py` and `test_halwa.py` pass with no model | done (PR #5; tests on main) |
| T03 | SQLite store with events, revisions, questions, dedupe by final ID; cue policy with control fixtures | Claude | 1 | opus | 06:00 | T02 | `test_cue.py`, `test_store.py` and `test_pipeline.py` (dedupe) pass; restart and reopen keep state | done (PR #5; tests on main) |
| T04 | FastAPI server, one WebSocket per session, replay mode, plain web recipe view | Claude | 2 | sonnet | 07:30 | T21, T03 | Labelled replay of the halwa fixture updates the browser live | done (PR #5) |
| T05 | Choose the runtime (D-015); fetch llama.cpp, Qwen3.5-4B and Whisper small with digest checks; Strands and ASR smoke tests | Claude | 0 | opus | 03:00 | none | Real Strands output printed; times recorded in `MEMORY.md` | done (smoke in MEMORY.md, PR #7) |
| T06 | Commit the baseline prototype folder into the repo (`baseline/`) after a secrets check | Claude | 0 | opus | 03:00 | none | `baseline/` on `main`, no keys or recordings; test counts in `MEMORY.md` | done (PR #6) |
| T07 | Live ASR: AudioWorklet 16 kHz PCM16 → WebSocket → Silero ONNX endpointing → faster-whisper small INT8; kitchen words in `hotwords` | Varun | 1–3 | sonnet | 07:00 | T01 | Final utterances with IDs and sample ranges reach a test endpoint; capture never waits on ASR | review (PR #11; live audio on the demo laptop not yet checked) |
| T08 | ASR comparison on the 12 clips: plain, hotwords or prompt, forced `hi` versus auto | Varun | 5 | sonnet | 12:00 | T07, T12 | Table in `MEMORY.md`: ghee correction right or wrong per clip, latency | todo |
| T09 | Strands agent module (`server/agent.py`): `LlamaCppModel`, schema-constrained Proposal, timeout, retry once, then pending; raw proposal kept for the trace view | Varun | 3 | sonnet | 08:30 | T05, T21 | Agent output and reducer decision shown together for line 5 | review (real Qwen correction shown in Linux Chromium, laptop trial pending) |
| T10 | Wire live path end to end: mic → ASR → agent and rules guard → reducer → UI, pause timer | Claude + Varun | 4 | sonnet | 10:00 | T04, T07, T09, T11 | 7-line script passes on the mic | review (PR #11, #12; seven-line mic run not yet done) |
| T11 | Screens and copy: consent, recording state, question card, recipe with history and play button, Strands trace panel; accessibility | Sachi | 1–2 | sonnet | 06:30 | T01 | Mock in `web/` reviewed by Mridul; 44 px targets, visible focus | review (PR #9, #13; owner and accessibility review open) |
| T12 | Record 12 consented test clips from `references/contracts/cases.json` (one speaker, unchanged WAVs) | Mridul | 1 | none | 06:00 | none | WAV files in `data/clips/` locally (never in git), list in `MEMORY.md` | todo |
| T13 | Culinary review: fixtures, question wording, cue answer | Mridul | 1 | opus (prepares questions) | 05:00 | T22 | Approved or changed in `DECISIONS.md` | todo |
| T14 | QA: run gates and 12-clip smoke test; report with denominators | Sachi | 5 | haiku | 12:00 | T10, T12, T28 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path | todo |
| T15 | Outsider usability check (someone who has not seen the app) | Sachi | 5 | none | 12:00 | T10 | Notes on where they hesitated | todo |
| T16 | Fix list from T14 and T15 | Claude + Varun | 5 | opus | 13:30 | T14, T15 | All core-path bugs closed | todo |
| T17 | Video: storyboard, record first take, edit under 3:00 with labels | Sachi | 6 | sonnet (captions) | 14:00 first take, 16:00 final | T16, T27, T28 | Video file approved by Mridul | todo |
| T18 | README, submission text, AI tools disclosure, credits | Claude (draft) + Sachi (check) | 7 | sonnet | 17:30 | T16, T25 | Draft PR; every claim matches the video | todo |
| T19 | Make repo public, upload video (unlisted), check signed out, submit form | Mridul | 7 | haiku (checklist) | 21:00 | T17, T18, T26, T29, T30 | Submission confirmation saved | todo |
| T20 | Docs review, PLAN.md, decisions D-015 to D-024 | Claude | 0 | opus | 03:00 | T01 | `docs/REVIEW-2026-12-20.md` and PLAN.md merged | done (PR #6) |
| T21 | Freeze the Proposal contract (D-018) as `server/proposal.py`, the agent context bundle and system prompt; map baseline functions to modules | Claude | 1 | opus | 03:30 | T20, T06 | Contract merged; DECISIONS.md row updated | done (PR #5 contract, PR #8 agent context) |
| T22 | Fixtures and failing tests from `references/contracts/cases.json`, the freeze lines and the pitfalls | Claude | 1 | sonnet | 04:00 | T21 | Tests exist and fail for the right reason | done (PR #8) |
| T23 | Fixture spelling variants (Devanagari, Latin, no punctuation); expected states unchanged | Claude | 1 | haiku | 04:30 | T22 | Variants added; expected states identical | done (PR #8) |
| T24 | Agent text eval: 12 smoke transcripts, 5 controls, 6 pitfalls through the real agent and validator | Varun | 3 | sonnet | 09:00 | T09, T22 | Table in `MEMORY.md` with denominators and warm latency | review (23 Linux CPU cases in MEMORY.md, laptop timings pending) |
| T25 | Record the exact rules line that allows local Strands as AWS use; recheck form fields and deadline | Mridul | 3 | haiku | 10:00 | none | Quote in `MEMORY.md` | todo |
| T26 | Publication decision: which private docs stay public, the `site/` folder, clean history or not (Q-5) | Mridul | 5 | opus (options) | 14:00 | none | Decision in `DECISIONS.md` | todo |
| T27 | Demo laptop readiness: warm-up script, close memory-heavy apps, network-off check, stage timings | Claude | 5 | sonnet | 11:00 | T10 | Warm-up in WORKFLOWS.md § 5; timings in `MEMORY.md` | todo |
| T28 | Rehearse the 7-line script 3 times and before each take; log stage timings | Mridul + Claude | 4, 6 | haiku | 10:00 | T10 | 3 runs logged; failures filed | todo |
| T29 | Final honesty review of README, submission text and video captions | Claude | 7 | opus | 18:00 | T17, T18 | Every claim traced to a measured number or removed | todo |
| T30 | Clean-checkout run in a new folder (clone, venv, fetch models, tests, start app) | Claude | 7 | haiku | 18:00 | T18 | Commands and output recorded | todo |
| T31 | Labelled audio-replay fallback: Mridul records the 7 demo lines once; replay feeds the WAV through the real pipeline | Claude | 3 | sonnet | 09:00 | T04, T07 | Replay of the WAV reaches the reducer, labelled "Prerecorded audio replay" | review (PR #12 audio replay; demo-line recording not yet made) |
| T32 | Pin exact versions after the green smoke (D-013): requirements, llama.cpp build, model digest, Whisper revision | Claude | 2 | haiku | 07:30 | T05 | Pinned file merged; versions in `MEMORY.md` | todo |

| T33 | Lexicon (`server/lexicon.py`): number words, units, food and action aliases, negation and intent words used by rules and reducer (named T20 in docs/INTERFACES.md) | Claude | 1 | opus | 05:00 | T21 | Lexicon tests pass | done (PR #5) |

## Per-person view

### Mridul (owner)
T12 record clips, T13 culinary review, T25 rules quote, T26 publication decision, T28 rehearsals (with Claude), T19 submit. Also records the 7-line replay WAV for T31, merges PRs and answers scope and culinary questions. Only you merge, make the repo public, upload the video and submit.

### Varun
T07 live ASR, T09 Strands agent module, T24 agent text eval, T08 ASR comparison, and T10 and T16 with Claude. Role: `miraaz-developer` (sonnet). Your numbers go in `MEMORY.md`.

### Sachi
T11 screens and copy, T14 QA, T15 usability check, T17 video, T18 check. Roles: `miraaz-design` (sonnet), `miraaz-qa` (haiku), `miraaz-release` (sonnet).

### Claude (agent)
T01, T05, T06 and T20 in Phase 0. T21, T02, T03, T04 and T33 are in review in PR #5 (branch `w/claude/core`). Then T22, T23, T32, T31, T10, T27, T16, T18 draft, T29 and T30. Works on `w/claude/...` branches and opens PRs. Does not merge, make the repo public, spend money or submit.

### Codex speech integration
T07 and the server portion of T10 (review). End-to-end microphone testing with actual weights and the cook remains open.

### Codex agent integration
T09 (review). Opt in with MIRAAZ_AGENT=1 and set MIRAAZ_LLM_PORT to the loopback llama-server port.
T24 still needs actual Qwen inference and timing.

## Handoff note format (paste in chat at each check-in)

```
<name> · <time IST>
Done: T.. (PR link)
Doing: T..
Blocked: T.. needs <what> from <who>
Numbers: <only measured ones, with denominators>
```

### Codex session controls
T11 (partial, review). Recording navigation, pause, stop, permission races and cue controls.
The separate design mock and human review remain with Sachi and Mridul.

### Codex combined follow-up
In review for T31 (mono WAV replay), T08/T24 (evaluation runner), T27 (startup warm-up), T32 (direct dependency pins), T11 (trace and playback), and T18 (development README). Real model results, consented clips, live rehearsals, accessibility review with a person, video and owner decisions remain open.

### Codex halwa build
Development, QA and release checks cover consent, review, source playback, correction choices, recovery, deletion and browser tests. The live demo still needs the team laptop, local model files, a consenting speaker and a learner. See [build status](BUILD-STATUS.md) for the remaining gates.

### Codex cookbook update
Design, development, QA and release checks cover the owner-requested language switch, gallery, local covers and step reader. See [cookbook notes](docs/COOKBOOK.md) for the design review and remaining human checks.

### Codex recording import
Design, development, QA and release work covers importing a voice recording, multilingual review, evidence playback and corrected copies. Human recording validation and the local Strands acceptance run remain open. See [recording checks](docs/RECORDINGS.md).

### Codex recipe PDF
Design, development, QA and release checks cover saved recipe downloads, three scripts, covers, page breaks and privacy. See [cookbook checks](docs/COOKBOOK.md).

### Codex household release
Design, architecture, development, QA and release work covers written review, recipe discovery, measured ingredient lists and the one-command local installer. The [deployment guide](deploy/README.md) lists the final target-machine checks.

### T16 follow-up · Shreyash and Mridul
English negation fix in review. Regression tests cover compound commands, missing apostrophes and a conflicting agent proposal.
