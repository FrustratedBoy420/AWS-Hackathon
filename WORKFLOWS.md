# WORKFLOWS.md: develop, test, debug, demo, ship

## Layout (target)

```
server/        app.py, asr.py, agent.py, proposal.py, rules.py, reducer.py, cuepolicy.py, store.py
web/           index.html, app.js, pcm-worklet.js
fixtures/      halwa.json, edge.json
tests/         test_reducer.py, test_cue.py, test_store.py, test_pipeline.py, test_halwa.py
scripts/       fetch_models.py, smoke_llm.py, smoke_asr.py (setup and smoke tests, not product code)
baseline/      the baseline prototype, byte-exact, read-only (D-020)
references/    verified sources, including contracts/ (read-only for agents)
data/          recordings, clips, SQLite files, smoke output (git-ignored)
models/        Qwen3.5-4B GGUF, faster-whisper small (git-ignored)
tools/         llama.cpp build (git-ignored)
```

### Baseline reuse map (D-009, D-020)

The baseline is a reference, not a drop-in. Its halwa state has five fixed fields (`carrots_kg`, `ghee_spoons`, `milk_cue`, `milk_stage`, `sugar_added`) and no steps or entries, so the reducer is new. Copy the parts below into `server/` with their tests.

| Baseline file | Reuse in | What to take | Leave behind |
|---|---|---|---|
| `evidence.py` | `server/rules.py` | Number words (do, dedh, dhai, Devanagari), unit and food word groups, negation, question and range checks, tokeniser | Onion and mixer routing (parked). Note: it maps "Ab dhai chamach ghee daalo" to a ghee correction and "Do chamach ghee bilkul nahi daala tha" to 2 spoons, both wrong under the freeze |
| `decisions.py` | `server/rules.py`, `server/agent.py` | `validate_evidence` guard ideas, the halwa prompt rules | The one-word action grammar (D-018 replaces it) |
| `halwa.py` | `server/reducer.py` | Idempotent apply, stale-revision rejection, typed value checks | The 5-field state |
| `quantity_guard.py` | `server/rules.py` | Range detection ("teen chaar") so ranges stay ranges | Onion-only logic |
| `local_agent.py`, `smoke_strands.py` | `server/agent.py` | One shared model behind a lock, a fresh `Agent` per call, control-token check on the quote | The llama-cpp-python provider (we use `LlamaCppModel`, D-015) |
| `voice.py`, `connect.py` | `server/asr.py` | Frame segmentation with pre-roll and trailing silence, capture never waits on ASR, flush on stop | torch Silero and SraVaani (D-019) |
| `engine.py`, `kitchen.py` | nothing now | Ideas for idempotency and replay order | Butter-chicken onion graph (parked) |

## 1. Set up (once per machine)

```powershell
py -3.13 -m venv .venv            # tested; 3.14 is not
.venv\Scripts\Activate.ps1
python -m pip install -U pip
python -m pip install -r requirements-dev.txt
python scripts\fetch_models.py    # about 3.25 GB: llama.cpp b13368, Qwen3.5-4B Q4_K_M, faster-whisper small
```

- `fetch_models.py` downloads only from the official sources and checks each SHA-256. An existing file is verified, never replaced.
- Start the local model server (D-015, D-016). Keep it bound to 127.0.0.1:

```powershell
tools\llama.cpp-b13368\llama-server.exe -m models\qwen3.5-4b\Qwen3.5-4B-Q4_K_M.gguf --host 127.0.0.1 --port 8080 -c 4096 -np 1 --reasoning off --no-webui
```

- Smoke tests: `python scripts\smoke_llm.py` (starts and stops its own server) and `python scripts\smoke_asr.py`.
- Ollama is not used (D-015). The baseline's `download.py` and llama-cpp-python path are for reproducing the baseline only.
- Never put AWS keys in the repo. Use a named profile in `~/.aws` only if the owner approves a cloud call.

## 2. Develop (each task)

1. Read `AGENTS.md`, `MEMORY.md`, `DECISIONS.md`. Find your task in `TEAM.md` and its phase in `PLAN.md`.
2. Pick the Claude model from the task's Model column (`/model opus`, `/model sonnet`, `/model haiku`).
3. Branch from `main`: `git switch -c w/<name>/<task>`.
4. Write or extend a fixture and a failing test first.
5. Implement the smallest change that passes it.
6. Run the gates (section 3).
7. Commit with a clear message. Open a PR. Mridul merges.
8. If you made a decision, add a row to `DECISIONS.md`. If a fact changed, update `MEMORY.md`. Update your row in `TEAM.md`.

## 3. Test gates

```powershell
python -m pytest -q        # tests/ only (pyproject.toml)
ruff check .               # includes the S security rules; skips baseline/
mypy server
```

- Fixture tests replay events one at a time. Assertions hold before the next event is supplied.
- Reducer tests need no ASR and no model. Proposals come from `rules.py` or stored agent outputs.
- Baseline reference suite (not a merge gate unless `baseline/` changes): `cd baseline; ..\.venv\Scripts\python.exe -X utf8 -m unittest`. Without `-X utf8`, 2 of 18 tests fail on Windows (cp1252 encoding).
- Live smoke test: the 12 clips of the `references/contracts/cases.json` smoke lines (Hinglish; self-corrections, a split correction, true "dahi", negation, future intent, and one with kitchen noise). English input is covered by text tests. Record per clip: first-pass correct, correct clarification, missed, silent wrong update, invalid tool call. One silent wrong update on the core path is a no-go.

## 4. Debug

| Symptom | Check first |
|---|---|
| Wrong quantity after correction | Transcript text. If the transcript is wrong, it is an ASR issue, not a reducer issue. |
| Duplicate ingredient | Idempotency key and segment revision dedupe in `store.py` |
| No cue question | `cuepolicy.py` transition detection and the pause timer, then whether the cue was already stated |
| Question asked twice | Question status in the `questions` table |
| UI frozen while model runs | Inference must run in the executor, not on the event loop |
| Slow turn | Time each stage: VAD end, ASR final, agent, validate, commit, push |
| Agent output is not JSON | Is llama-server running with `--reasoning off`? Is `json_schema` set in the `LlamaCppModel` params (D-016)? |
| Agent call very slow or the laptop swaps | Free RAM. Close Chrome tabs and other apps. The model needs about 3 GB, Whisper about 0.5 GB. |
| `UnicodeDecodeError` in baseline code | Run with `python -X utf8` |

Keep a short note of each real bug and its fix in the iteration log in `DECISIONS.md`.

## 5. Rehearse and record the demo

1. Close memory-heavy apps. Warm ASR and the model before recording (T27 adds a warm-up script). Keep the cold start out of the take.
2. Run the 7-line script from `MEMORY.md` live. Keep the correction and its screen update in one continuous shot.
3. Show the Strands output beside the reducer decision.
4. Label the take: "Scripted test lines, processed live" or "Prerecorded audio replay, processed by Miraaz during this take".
5. Show one honest limitation.
6. Keep the video under 3:00. Check the YouTube link signed out.

## 6. Ship (owner approves each step)

1. Clean checkout on a second folder: set up, fetch models, run tests, start the app (T30).
2. README: problem, how it works, AWS contribution (only true claims), how to run, measured results with denominators, limitations, AI tools disclosure (planning and coding, including the Claude models), credits.
3. Check that no recordings, keys or personal data are in git history. Settle which private planning docs stay (T26).
4. Make the repo public. **Owner only.**
5. Submit the official form by 21:00 IST. **Owner only.** Save the confirmation.

## Schedule

The schedule, gates and cut lists live in `PLAN.md` (D-022). Summary, IST, 20 Dec:

| By | Milestone |
|---|---|
| 03:00 | Runtime chosen, smoke numbers recorded, baseline imported, plan merged |
| 06:00 | Reducer, rules, store, cue policy and fixtures pass with no model |
| 07:30 | Server and web UI in labelled replay mode |
| 09:00 | Real Strands proposal for the correction line, live mic finals reach the server |
| 10:00 | 7-line script passes on the mic |
| 13:30 | 12-clip smoke test, usability check, fixes; feature freeze |
| 14:00 | First complete take |
| 16:00 | Final cut |
| 18:00 | README, clean checkout, honesty review |
| 21:00 | Submitted (owner) |

### Local Strands mode (T09)

Start the local llama-server from §1 with thinking off. On machines where port 8080 is reserved, use `--port 8787` and match it in the app. From the activated repository root in Bash run
`MIRAAZ_PORT=8765 MIRAAZ_AGENT=1 MIRAAZ_LLM_PORT=8787 python -m server.app`.
In PowerShell set the corresponding process environment variables before running the module.
Inspect **How Miraaz decided** for the raw proposal, validation decision and attribution.
Each request has a 20 second deadline and one retry on provider errors. An invalid or conflicting response stays pending. Omit MIRAAZ_AGENT for labelled rules mode.

### Local microphone (T07, T10)

From the repository root, run `python scripts/fetch_models.py whisper` once. Start the server with
`MIRAAZ_ASR=1 MIRAAZ_PORT=8765 python -m server.app` in the activated Bash environment.
On PowerShell set `$env:MIRAAZ_ASR="1"` before `python -m server.app`. Add the T09 variables to use Strands.
The local weights must be present at startup. No remote inference fallback is configured.
Use the browser on the same machine and select Live mic. Text only is the default. With opt-in, the server writes
recognized speech segments under data/clips/cues and its speech subdirectory. Finish releases the mic, drains pending audio and opens review. Save explicitly or return to a draft later. Confirm deletion only for disposable test recipes.
A frame gap or overload requires a new session. Check the trace for ASR time. The synthetic PCM tests use
simulated transcripts and do not measure Whisper accuracy.

### Integrated rehearsal and measurement

Start the appropriate services in the README. Set MIRAAZ_WARMUP=1 on the app to run the enabled stages before capture. A greeting must return a validated no_change. Test typed or sample text first, then select a mono WAV with the speaker's consent for a labelled audio rehearsal. Use the microphone separately for the three live rehearsals. Record failures as well as timings.

Run `python -m scripts.evaluate` for the rules baseline, then `python -m scripts.evaluate --agent-port 8787` for agent proposals plus the validator. With consented 01.wav through 12.wav under data/clips, add `--clips data/clips` for the ASR comparison. The input WAVs stay separate from the playback directory. The warm statistics exclude the first case in each group of settings. Per-case processing times exclude the separately printed ASR time.
