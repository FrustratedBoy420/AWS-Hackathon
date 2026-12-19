# WORKFLOWS.md: develop, test, debug, demo, ship

## Layout (target)

```
server/        app.py, asr.py, agent.py, rules.py, reducer.py, cuepolicy.py, store.py
web/           index.html, app.js, pcm-worklet.js
fixtures/      halwa.json, edge.json
tests/         test_reducer.py, test_cue.py, test_dedupe.py, test_halwa.py
references/    verified sources (read-only for agents)
data/          recordings and SQLite files (git-ignored)
```

Code from the baseline prototype (`Miraaz-Handoff/baseline/Miraaz-Model-Trials/`) moves into `server/` module by module. Each move comes with its tests.

## 1. Set up (once per machine)

```powershell
py -3.13 -m venv .venv            # tested; 3.14 is not
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements-dev.txt
```

- Ollama path: install Ollama, then `ollama pull qwen3:4b`. Set `OLLAMA_NO_CLOUD=1` for offline rehearsal.
- llama.cpp path (baseline): `python download.py 4b` checks the GGUF digest in `weights.json`.
- Never put AWS keys in the repo. Use a named profile in `~/.aws` only if the owner approves a cloud call.

## 2. Develop (each task)

1. Read `AGENTS.md`, `MEMORY.md`, `DECISIONS.md`.
2. Branch from `main`: `git switch -c w/<role>/<short-task>`.
3. Write or extend a fixture and a failing test first.
4. Implement the smallest change that passes it.
5. Run the gates (section 3).
6. Commit with a clear message. Open a PR. A human merges.
7. If you made a decision, add a row to `DECISIONS.md`. If a fact changed, update `MEMORY.md`.

## 3. Test gates

```powershell
python -m pytest -q
ruff check .
mypy server
```

- Fixture tests replay events one at a time. Assertions hold before the next event is supplied.
- Reducer tests need no ASR and no model. Proposals come from `rules.py` or stored agent outputs.
- Live smoke test: 12 short clips (Hindi, English, mixed, fan noise, self-corrections, true "dahi", negation, future intent). Record per clip: first-pass correct, correct clarification, missed, silent wrong update, invalid tool call. One silent wrong update on the core path is a no-go.

## 4. Debug

| Symptom | Check first |
|---|---|
| Wrong quantity after correction | Transcript text. If the transcript is wrong, it is an ASR issue, not a reducer issue. |
| Duplicate ingredient | Idempotency key and segment revision dedupe in `store.py` |
| No cue question | `cuepolicy.py` transition detection and the pause timer, then whether the cue was already stated |
| Question asked twice | Question status in the `questions` table |
| UI frozen while model runs | Inference must run in the executor, not on the event loop |
| Slow turn | Time each stage: VAD end, ASR final, agent, validate, commit, push |

Keep a short note of each real bug and its fix in the iteration log in `DECISIONS.md`.

## 5. Rehearse and record the demo

1. Warm ASR and the model before recording. Keep the cold start out of the take.
2. Run the 7-line script from `MEMORY.md` live. Keep the correction and its screen update in one continuous shot.
3. Show the Strands output beside the reducer decision.
4. Label the take: "Scripted test lines, processed live" or "Prerecorded audio replay, processed by Miraaz during this take".
5. Show one honest limitation.
6. Keep the video under 3:00. Check the YouTube link signed out.

## 6. Ship (owner approves each step)

1. Clean checkout on a second folder: set up, run tests, start the app.
2. README: problem, how it works, AWS contribution (only true claims), how to run, measured results with denominators, limitations, AI tools disclosure, credits.
3. Check that no recordings, keys or personal data are in git history.
4. Make the repo public. **Owner only.**
5. Submit the official form by 21:00 IST. **Owner only.** Save the confirmation.

## Schedule (IST, 20 Dec)

| By | Milestone |
|---|---|
| 03:00 | Reducer, rules, fixtures, tests pass with no model |
| 06:00 | Server, recorder, live recipe view, replay mode |
| 09:00 | Live ASR and real Strands smoke test, or choose a fallback |
| 10:00 | 7-line script passes on the mic |
| 12:00 | 12-clip smoke test and outsider usability check |
| 14:00 | First complete take |
| 16:00 | Final cut, no new features |
| 18:00 | README, repo, links checked |
| 21:00 | Submit |
