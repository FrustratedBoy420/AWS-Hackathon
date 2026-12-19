# TEAM.md: who does what, and how we stay in sync

Today is Sunday 20 Dec 2026. Submit target **21:00 IST**. Every person and every agent reads this file first, then `AGENTS.md`.

> Assumption: the two teammates are **Sachi Jha** (listed in README) and **Shreyash** (named in the handoff). Swap names if that is wrong. The tasks stay the same.

## Start here (each person, about 15 minutes)

```powershell
git clone https://github.com/FrustratedBoy420/AWS-Hackathon.git
cd AWS-Hackathon
git switch main; git pull
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements-dev.txt
python -c "import strands, faster_whisper, fastapi; print('ok')"
```

Then open Claude Code (or any coding agent) in the repo. It reads `CLAUDE.md`, which loads `AGENTS.md`, so every agent follows the same rules. Tell your agent which role you are: `miraaz-design`, `miraaz-architect`, `miraaz-developer`, `miraaz-qa` or `miraaz-release` (in `.claude/agents/`).

Versions tested on 20 Dec: Python 3.13, strands-agents 1.70.0, faster-whisper 1.2.1, ctranslate2 4.9.4, fastapi 0.168.3, uvicorn 0.58.0, pydantic 2.14.4, numpy 2.5.5, pytest 9.2.0, ruff 0.17.8, mypy 2.5.0. Python 3.14 is not tested.

## How we sync

| What | Rule |
|---|---|
| Source of truth | `main` on GitHub. Pull before you start each task. |
| Branches | `w/<name>/<task>`, for example `w/sachi/consent-screen`. Never push to `main`. |
| Merge | Open a PR. Mridul (or the person named in the task) merges after gates pass. |
| Task board | The table below. Change your own row's status in your PR: todo → doing → review → done. |
| Decisions | Any decision goes in `DECISIONS.md` as a new row. Do not decide in chat only. |
| Facts | A changed fact (a measured number, a new install, a blocker) goes in `MEMORY.md`. |
| Check-ins | 06:00, 10:00, 14:00, 18:00 IST. 5 minutes each. Each person says: done, doing, blocked. |
| Blocked | Post in the team chat with the task ID and what you need. If it is a culinary or scope question, tag Mridul. |
| Files you share | Only through git. No secrets, no recordings, no `.venv` in commits. |

## Task board

Status: todo, doing, review, done. "Claude" means the Claude Code agent on Mridul's laptop.

| ID | Task | Owner | Due (IST) | Depends on | Done when | Status |
|---|---|---|---|---|---|---|
| T01 | Workspace brain: AGENTS, MEMORY, DECISIONS, WORKFLOWS, TEAM, references, roles, venv | Claude | 01:30 | none | Files merged, venv imports pass | review |
| T02 | Move baseline `engine.py`, `quantity_guard.py`, halwa rules into `server/rules.py` and `server/reducer.py` | Claude | 03:00 | T01, baseline folder | `tests/test_reducer.py` passes the 7-line halwa fixture and edge cases with no model | todo |
| T03 | SQLite store with revisions, questions, dedupe; cue policy with control fixtures | Claude | 04:30 | T02 | `test_cue.py`, `test_dedupe.py` pass; restart and reopen keeps state | todo |
| T04 | FastAPI server, WebSocket, replay mode, plain web recipe view | Claude | 06:00 | T03 | Replay of halwa fixture updates the browser live | todo |
| T05 | Install Ollama and pull `qwen3:4b`; run `smoke_strands.py` from the baseline | Mridul | 03:00 | none | Real Strands output printed; time recorded in `MEMORY.md` | todo |
| T06 | Commit the baseline prototype folder into the repo (`baseline/`) after a secrets check | Mridul | 01:30 | none | `baseline/` on `main`, no keys or recordings | todo |
| T07 | Live ASR: browser mic → faster-whisper small INT8 with VAD; try an initial prompt with kitchen words | Shreyash | 06:00 | T01 | Final utterances with timestamps reach a test endpoint | todo |
| T08 | ASR comparison on the same 12 clips: Whisper plain, Whisper with prompt, and (if access granted) SraVaani 1.5 | Shreyash | 09:00 | T07, T12 | Table in `MEMORY.md`: ghee correction right or wrong per clip, latency | todo |
| T09 | Strands agent module (`server/agent.py`): Proposal schema, 8 s timeout, retry once, rules first | Shreyash | 09:00 | T02, T05 | Agent output and reducer decision shown together for line 5 | todo |
| T10 | Wire live path end to end: mic → ASR → rules/agent → reducer → UI | Claude + Shreyash | 10:00 | T04, T07, T09 | 7-line script passes on the mic | todo |
| T11 | Screens and copy: consent, recording state, question card, recipe with history and play button; accessibility | Sachi | 06:00 | T01 | Mock in `web/` reviewed by Mridul; 44 px targets, visible focus | todo |
| T12 | Record 12 consented test clips (Hindi, English, mixed, fan noise, self-corrections, "dahi", negation) | Mridul | 05:00 | none | WAV files in `data/clips/` locally (never in git), list in `MEMORY.md` | todo |
| T13 | Culinary review: fixtures, question wording, cue answer | Mridul | 05:00 | T02 | Approved or changed in `DECISIONS.md` | todo |
| T14 | QA: run gates and 12-clip smoke test; report with denominators | Sachi | 12:00 | T10, T12 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path | todo |
| T15 | Outsider usability check (someone who has not seen the app) | Sachi | 12:00 | T10 | Notes on where they hesitated | todo |
| T16 | Fix list from T14 and T15 | Claude + Shreyash | 13:30 | T14, T15 | All core-path bugs closed | todo |
| T17 | Video: storyboard, record first take, edit under 3:00 with labels | Sachi | 14:00 first take, 16:00 final | T16 | Video file approved by Mridul | todo |
| T18 | README, submission text, AI tools disclosure, credits; clean-checkout test | Claude (draft) + Sachi (check) | 18:00 | T16 | Clean clone runs; every claim matches the video | todo |
| T19 | Make repo public, upload video (unlisted), check signed out, submit form | Mridul | 21:00 | T17, T18 | Submission confirmation saved | todo |

## Per-person view

### Mridul (owner)
T05 Ollama and Strands smoke, T06 commit baseline, T12 record clips, T13 culinary review, T19 submit. Also merges PRs and answers scope and culinary questions. Only you make the repo public and submit.

### Shreyash
T07 live ASR, T08 ASR comparison, T09 Strands agent module, T10 and T16 with Claude. Role: `miraaz-developer`. Your numbers go in `MEMORY.md`.

### Sachi
T11 screens and copy, T14 QA, T15 usability check, T17 video, T18 check. Roles: `miraaz-design`, `miraaz-qa`, `miraaz-release`.

### Claude (agent)
T01 to T04 now, then T10, T16 and the T18 draft. Works on `w/claude/...` branches and opens PRs. Does not merge, make the repo public, spend money or submit.

## Handoff note format (paste in chat at each check-in)

```
<name> · <time IST>
Done: T.. (PR link)
Doing: T..
Blocked: T.. needs <what> from <who>
Numbers: <only measured ones, with denominators>
```
