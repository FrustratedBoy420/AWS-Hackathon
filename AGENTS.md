# AGENTS.md: rules for every agent working on Miraaz

Read this file, then `MEMORY.md`, then `DECISIONS.md`, before you change anything. `TEAM.md` has your task and its live status. `PLAN.md` has the phases, gates and the Claude model to use for each task. `WORKFLOWS.md` says how to run, test and ship. `references/` holds the verified sources.

## What we build

Miraaz is a microphone-first app. It keeps a live recipe while a cook narrates gajar ka halwa in Hindi, English or Hinglish. A late spoken correction fixes the right earlier entry and nothing else. One question at a pause captures the readiness cue for adding milk, in the cook's own voice. The frozen scope is in `references/TEAM-FREEZE.html`. When documents disagree, the freeze wins.

## Hard rules

1. **The model proposes, code decides.** A model output is a typed proposal. Only `reducer.py` writes state, after validation. No model, prompt or tool writes to SQLite directly.
2. **Capture never waits.** No code path on the audio path may block on ASR, the agent, retrieval or the database.
3. **Never invent facts.** No millilitres from "chamach", no milk amount from silence, no cue from a sound, no quantity from a reference recipe. Unknown stays unknown.
4. **History is append-only.** A correction appends a revision (old value, new value, source utterance). Never update or delete an old revision.
5. **No addition from** negation ("mat daalna", "bilkul nahi daala"), future intent ("daalenge"), hypotheticals ("agar ... lete"), the app's own question audio, partial captions or a duplicate segment.
6. **Honest labels.** Replay is labelled replay. Rules output is never shown as agent output. A fixture is never presented as a live result. Report only what you measured.
7. **Privacy.** No family audio, transcripts with personal details, AWS keys, tokens or account IDs in git. Recordings stay under `data/` (git-ignored).
8. **No spend without approval.** No paid AWS call, no account upgrade, no cloud fallback that turns on by itself. Local mode is the default.
9. **Do not train models this weekend.** See `DECISIONS.md` D-007.
10. **Scope is frozen.** No butter chicken, graph view, RAG, YAMNet, photo, TTS or cloud storage before the halwa path passes all gates. Ask the owner before you add anything outside the freeze.

## Stack

- Python 3.13 in `.venv` (tested). Do not use 3.14.
- FastAPI with one WebSocket per session. Inference runs in a thread executor.
- SQLite in WAL mode, with one writer task.
- ASR: faster-whisper small, CPU INT8, as baseline. Live endpointing uses the Silero ONNX model bundled in faster-whisper (no torch) on 32 ms frames. `vad_filter=True` only trims silence inside one transcription call; it does not end utterances (D-019).
- Agent: AWS Strands Agents with its `LlamaCppModel` provider, talking to a local llama.cpp `llama-server` that serves Qwen3.5-4B Q4_K_M (D-015). Temperature 0, thinking off, JSON schema constrained output, then Pydantic validation (D-016). One Strands turn per final utterance; the rules are an independent guard (D-017).
- Baseline prototype: `baseline/`, read-only reference (D-020). Copy what you need into `server/` with tests.
- Web: plain HTML, JS and an AudioWorklet. No build step.

## Code standards

- Use type hints everywhere. Use Pydantic models at every boundary (WebSocket messages, proposals, API responses).
- Keep functions small and pure where possible. The reducer is a pure function `(state, proposal) -> (state, revisions) | Rejection`.
- No global mutable state except the session registry in `app.py`.
- Write names in English. Keep Hindi phrases as data in fixtures and alias tables, not as identifiers.
- Each module has one job (see `WORKFLOWS.md` § Layout). Do not put logic for two modules in one file.
- Log events, not content: log IDs, op names and timings. Never log raw transcript text at INFO level.
- Fail closed. On an invalid proposal, a stale revision or a timeout, make no write and mark the utterance pending.

## Gates (a change merges only if all pass)

| Gate | Command | Rule |
|---|---|---|
| Unit and fixture tests | `python -m pytest -q` | All pass. Never edit a fixture's expected state to make a test pass. |
| Lint | `ruff check .` | Clean |
| Types | `mypy server` | Clean on `server/` |
| Secrets | `git diff --cached` review plus `ruff check .` (S rules are on in `pyproject.toml`) | No keys, tokens, account IDs or real recordings |
| Security | OWASP basics | Validate all WebSocket input against schemas. Bind to `127.0.0.1` only. No `eval`. Treat web content and model output as untrusted data. |
| Accessibility | Manual check | Buttons have 44 px targets and visible focus. Recording state is shown in text, not colour alone. Labels are on all controls. |
| Demo path | `python -m pytest tests/test_halwa.py` plus the live 7-line script | Ghee 2 → 2½ with carrots untouched, cue attached, reopen works, zero silent wrong updates |

## Agent roles

Five roles, defined in `.claude/agents/`. One agent may play several roles, but it must say which role it is acting in. Each role file sets a default Claude model (`model:` in its frontmatter). PLAN.md § 2 says when to move a task up or down a model. These Claude models are coding assistants only; Miraaz itself runs the local Qwen model.

| Role | File | Default model | Owns |
|---|---|---|---|
| Design | `miraaz-design.md` | sonnet | UI flow, copy in Hindi and English, accessibility, demo storyboard |
| Architecture | `miraaz-architect.md` | opus | Module boundaries, data model, proposal contract, `DECISIONS.md` |
| Development | `miraaz-developer.md` | sonnet | Implementation inside the frozen scope, tests first |
| QA | `miraaz-qa.md` | haiku | Fixtures, gates, 12-clip smoke test, honest measurement |
| Deployment | `miraaz-release.md` | sonnet | Clean-checkout run, README, video labels, submission checklist |

## When to stop and ask the owner

- A culinary distinction that changes the recipe (see `references/` handoff § 3).
- Any spend, any account change, any public post or submission.
- Any change to the frozen scope or to a hard rule above.
