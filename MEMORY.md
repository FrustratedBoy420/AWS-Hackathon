# MEMORY.md: project knowledge

Persistent facts for any agent picking up this repo. Update this file when a fact changes. Put dated entries in the log at the bottom.

## Event

- AWS Builder Center × WeMakeDevs, Bharat Builds Winter Hacks. Prompt: "Andaaz Se".
- Build window: 17 Dec 2026 08:00 IST to the end of Sun 20 Dec. Team submit target is **21:00 IST, 20 Dec**. The organiser cutoff is midnight IST.
- Submission needs a public repo with honest history, a YouTube video under 3:00 (checked signed out), a short write-up of problem, build and AWS use, and disclosure of AI tools.
- Judging: idea and impact, built on AWS, design and usability, execution, demo video. No published weights.
- AWS use is mandatory for prizes. AWS open-source projects (Strands Agents) count, including local execution.

## Team

- Mridul Jaiswal: owner, cooking expertise (nihari, makhni, korma, yakhni pulao), systems engineering.
- Sachi Jha: member (design, QA, video).
- Varun: member (speech and Strands agent). Takes the engineering role the handoff docs name "Shreyash".
- Task owners: see TEAM.md task board.

## Product in one line

Miraaz listens while someone cooks, keeps a changing model of the kitchen, and saves the family's method as a recipe a first-timer can follow, with the cook's own words at the steps that need them.

## Frozen demo (7 lines)

1. Consent, then Start.
2. "Aaj gajar ka halwa bana rahe hain." Dish is set.
3. "Do chamach ghee daala." Ghee is 2 chamach.
4. "Ab gajar daal ke bhuno." Carrots step is added, with no question.
5. "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha." Ghee becomes 2½ with one revision. Carrots are untouched.
6. "Ab doodh daalo." Milk step with amount not specified. Cue question asked at a pause.
7. Cook's answer attaches as the cue for step 3. Stop, reopen, play the clip.

## What already exists

- `references/TEAM-FREEZE.html`: frozen scope (the freeze wins on scope).
- `references/contracts/`: `proposal.schema.json` (the five proposal ops) and `cases.json` (5 demo lines, cue question, 12 smoke cases, 5 controls), copied byte-identical from the owner's pack on 20 Dec.
- `baseline/`: the baseline prototype, copied byte-exact from `Miraaz-Handoff/Miraaz/baseline/Miraaz-Model-Trials/` on 20 Dec (D-020). 48 files plus `baseline/.gitattributes`. Nothing was excluded: no audio, keys, tokens, emails or absolute paths were found, and `pilot/` was checked clean. The voice names "priyamvada" and "rohan" in its logs are Piper synthetic voices. `recordings.csv` is a blank template.
- `docs/miraaz/`: handoff, service plan, comparison, research PDF, explainer page (tracked).
- `docs/design.html`: design and workflow page. The same page is a private Claude artifact (link in `references/README.md`).
- `scripts/`: `fetch_models.py` (pinned downloads with SHA-256 checks), `smoke_llm.py`, `smoke_asr.py`.
- The owner's local folder `Miraaz-Handoff/Miraaz/` (beside this repo, not in git) also holds `START-HERE.md`, `PRD.md`, `TECHNICAL.md`, `DELIVERY.md`, `verify.py` and `speech/Miraaz-Live-ASR-Test/`. START-HERE says to keep the pack private and build the public project in a clean tree (Q-5, Q-8, T26). The speech kit was not imported: it holds 4 synthetic Piper WAVs, an 8.6 MB HTML page with the same audio embedded, needs PyTorch, and was measured on a shared Linux AMD EPYC server, not on the demo laptop.

## Measured results from the baseline (team's own runs, 19 Dec)

Scope labels matter. None of these numbers measures the new JSON proposal, the step and entry data model, or live speech on the demo laptop. Re-measure before any README or video claim (T24, T14, T29).

- 46 written utterances: rules alone got 36/46. Rules first with Qwen3.5 4B as fallback got 45/46. Corrections with rules got 9/9. No fine-tuning. Scope: the model chose one word from a fixed list under a GBNF grammar, on single written utterances. No freeze demo line is among the 46.
- Speech stress check: rules plus Qwen 4B got 48/48 on reference text and 36/48 on Whisper Small transcripts. **All four transcribed ghee corrections failed.** ASR is the weak link, not the LLM. Scope: synthetic Piper voices (quiet and fan noise), not real speakers.
- Real Strands SDK with local Qwen 4B: 7.69 s to choose a question (including model load), then 6.13 s to extract a cue. CPU, text only. Scope: a butter-chicken question, not the halwa cue.
- Known failures: "Do chamach ghee bilkul nahi daala tha" produced 2 spoons. "Agar chaar pyaaz lete toh swaad badal jaata" produced 4 onions.
- SraVaani 1.5 was not run (gated access).
- Speech kit (other machine, synthetic audio): Maya mixed-script adjusted WER 11.22% with p95 delay 5.783 s; Maya native 7.37% with p95 15.753 s; hosted SraVaani demo 2.24%.

### Rechecked on the demo laptop, 20 Dec 01:20–01:35

- Baseline tests (`cd baseline; ..\.venv\Scripts\python.exe -m unittest`, Python 3.13): **16/18 pass, 2 errors** (`test_kitchen` missing-transcript and mixed cases: `UnicodeDecodeError`, because `Path.read_text()` uses cp1252 on Windows). With `python -X utf8 -m unittest`: **18/18 pass**. Baseline code unchanged.
- `quantity_guard.py` self-check: passed 16 range controls and one field-isolation check.
- `kitchen.py --demo --dish halwa` (rules only) runs. Final draft: carrots 1 kg, ghee 2.5 spoons, milk cue, milk added, sugar added.
- Recomputed from the imported logs (no model run): `compare.py 4b` gives hybrid 45/46, halwa subset 16/16, corrections 9/9. `stress.py 4b` gives reference 48/48, transcript 36/48 (quiet 18/24, noise 18/24). `noise_check.py` (rules only) gives reference 48/48, transcript 17/48.
- Baseline rules on freeze lines (`evidence.route('halwa', [], line)`): "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha." gives ghee 2.5 (rules alone resolve it). "Do chamach ghee daala." gives ghee 2. "Ghee mat daalna." gives skip. **Wrong under the freeze:** "Do chamach ghee bilkul nahi daala tha." gives ghee 2, and "Ab dhai chamach ghee daalo." gives a ghee 2.5 correction instead of a new instruction. "Ab gajar daal ke bhuno.", "Ab doodh daalo.", "Nahi, dahi chamach." and "Kal ghee daalenge." give no route.

## Runtime and downloads (D-015, 20 Dec)

All from official sources. The llama.cpp zip and Whisper files are SHA-256 checked by `scripts/fetch_models.py`. The Qwen GGUF finished at 02:14 and `fetch_models.py qwen` verified it (2,740,937,888 bytes, SHA-256 below). Total new download about 3.25 GB. Nothing needed admin rights, an account, payment or a licence prompt.

| Item | Source | Size | SHA-256 |
|---|---|---|---|
| llama.cpp b13368 (= release v1.2.0) Windows CPU x64 zip, extracted to `tools/llama.cpp-b13368/` (69 MB) | github.com/ggml-org/llama.cpp releases | 27,446,602 bytes | `6ddc1b22f4d41c191097cb1474e6ccc64d76f006c2b178cb04c61e64cddc103f` |
| `Qwen3.5-4B-Q4_K_M.gguf` in `models/qwen3.5-4b/` (Apache-2.0, not gated) | huggingface.co/unsloth/Qwen3.5-4B-GGUF | 2,740,937,888 bytes | `00fe7986ff5f6b463e62455821146049db6f9313603938a70800d1fb69ef11a4` (same file as the baseline's `weights.json`) |
| faster-whisper small `model.bin` plus config, tokenizer and vocabulary in `models/faster-whisper-small/` (MIT, revision `536b0662742c02347bc0e980a01041f333bce120`) | huggingface.co/Systran/faster-whisper-small | 483,546,902 bytes (model.bin), about 486 MB in all | `3e305921506d8872816023e4c273e75d2419fb89b24da97b4fe7bce14170d671` |

- `llama-server.exe --version`: "1.2.0-dev (build 13368, commit 7b923e60a)". Plain executable, no installer, no background service.
- Not downloaded: Ollama (its Windows installer is 2,080,988,552 bytes; the zip is 1.78 GB), the Vulkan build (about 31 MB, needs approval, Q-7), any other model.

## Smoke results on the demo laptop (20 Dec)

### ASR (`scripts/smoke_asr.py`, 01:42–01:45)

Synthetic audio only: Windows TTS voice "Microsoft Zira Desktop" (English, the only voices installed are David and Zira), 16 kHz mono PCM16. No family recording. The Hinglish line is read by an English voice, so its transcript says nothing about Hindi accuracy. Chrome was open, about 2.2 GB RAM free, and the 2.7 GB model download was running. faster-whisper small, CPU, int8, `beam_size=1`, `vad_filter=True`.

- Load time (import plus model): 3.70 s (default threads), 3.48 s (8 threads).
- English clip (9.43 s): transcript exactly matches the reference with auto and with forced `en`.
- Hinglish clip (5.53 s): "Jogi Peli Dala T.H.A. Wo Duna Hii Dai Kamaj T.H.A." with auto and forced `en`; forced `hi` gives Devanagari that does not match.
- Real-time factor (seconds of compute per second of audio):

| Threads | Clip | auto | forced `en` | forced `hi` |
|---|---|---|---|---|
| default | English | 1.30 | 0.667 | 7.36 (hallucination loop, 69 s) |
| default | Hinglish | 2.16 | 1.04 | 1.11 |
| 8 | English | 0.83 | 0.40 | not run |
| 8 | Hinglish | 1.38 | 0.80 | not run |

- Reading: language detection adds about 3.5 s per call. Forcing `hi` on English audio caused a long hallucination. These numbers are slower than live use needs. T27 must re-measure with Chrome closed and the download finished; T08 picks the language setting on the 12 real clips.

### LLM (`scripts/smoke_llm.py`)

02:15, `smoke_llm.py --modes schema --warm 1`. Real Strands `LlamaCppModel` calls to local llama-server b13368 with Qwen3.5-4B Q4_K_M, `--reasoning off`, `-c 4096`, default threads. About 3.2 GB RAM free, Chrome open. The script uses its own older proposal sketch (`target_step_id`, numeric `qty`), not the owner schema in `server/agent_context.py` (T21).

- Model load (process start to /health OK): 8.02 s.
- Correction ("... do nahi, dhai chamach tha"): valid 2/2, correct 2/2, strict 2/2. Cold 9.47 s, warm 5.77 s. Output: correct ghee to 2.5 chamach.
- Negation ("Do chamach ghee bilkul nahi daala tha"): valid 2/2, strict 0/2. Both runs proposed `correct` ghee to qty 0 instead of `no_change`. Cold 7.17 s, warm 6.17 s.
- Reading: the local model is valid JSON every time and gets the named correction, but it misreads the negation line. Without a guard that would be a silent wrong write. The rules guard (D-017) returns `no_change` there, so `RealPipeline` writes nothing and marks the line pending. Four calls per case is not a rate; T24 measures the real agent on the 12 smoke transcripts with the owner schema.
- Warm 5.8–6.2 s per turn is above the 3 s visible-change target; T27 re-measures with Chrome closed.

## Library facts found on 20 Dec

- Strands 1.70 has `LlamaCppModel` (`strands.models.llamacpp`). It passes `json_schema` and `grammar` params to llama-server and its `structured_output()` uses `json_schema`. It passes only known params (`chat_template_kwargs` is dropped), so thinking is turned off on the server with `--reasoning off`.
- The llama.cpp and Ollama providers ignore `tool_choice`, so Strands cannot force the model to call the structured-output tool. Hence D-016: schema-constrained output plus Pydantic validation.
- The `openai` package is not installed; `ollama` 0.6.5 is.
- faster-whisper 1.2.1 with PyAV 19.1.0: passing a file path to `transcribe()` fails with `TypeError: open() got an unexpected keyword argument 'metadata_errors'`. Passing a float32 numpy array works (the server path). T32 pins a working pair.
- faster-whisper bundles `assets/silero_vad_v6.onnx` (`faster_whisper.vad.get_vad_model()`). Its `SileroVADModel.__call__` resets the recurrent state on every call, so T07 must keep its own state or feed overlapping windows for streaming endpointing. `vad_filter=True` only trims silence inside one call (D-019). `transcribe()` accepts `hotwords` and `initial_prompt`.

## Machine facts (owner's laptop, 20 Dec)

- HP Victus 15-fa1xxx, Intel i5-12450H (8 cores, 12 threads), 16 GB RAM, NVIDIA RTX 2050 with 4 GB (not used; CPU only, D-023). Windows 11.
- Free RAM was only 2.15–2.35 GB during setup with Chrome open (memory compression about 1.75 GB). The model needs about 3 GB and Whisper about 0.5 GB. Close memory-heavy apps before rehearsals and takes.
- Disk: D: about 40 GB free, C: about 46 GB free. Download speed about 0.8–1.1 MB/s.
- Python 3.14.3 default, Python 3.13 also installed. Git `core.autocrlf=true` (hence `baseline/.gitattributes`).
- `.venv` on Python 3.13 installs and imports cleanly: strands-agents 1.70.0, faster-whisper 1.2.1, ctranslate2 4.9.4, av 19.1.0, fastapi 0.168.3, uvicorn 0.58.0, pydantic 2.14.4, numpy 2.5.5, onnxruntime 1.32.0, pytest 9.2.0, ruff 0.17.8, mypy 2.5.0.
- Text-to-speech voices installed: Microsoft David and Zira (English only).
- Claude in Chrome default device was not connected on 20 Dec.

## Log

- 2026-12-19: handoff, service plan, freeze and baseline trials written.
- 2026-12-20 00:41: design page made. Workspace brain files (this set) added from the "workspace brain first" method.
- 2026-12-20 01:20–02:00: docs review (`docs/REVIEW-2026-12-20.md`), runtime chosen (D-015), llama.cpp and Whisper fetched with digest checks, ASR smoke test run, baseline and contracts imported, PLAN.md written, TEAM.md aligned. LLM smoke test pending.
- 2026-12-20 01:55: core slice in PR #5 (branch `w/claude/core`, not merged): 99 tests pass, ruff and mypy clean, rules fallback only (D-025).
- 2026-12-20 02:15: PR #7 (T21 agent context, T22 pitfalls, T23 variants, rule fixes): 124 tests pass. Qwen GGUF verified; LLM smoke run (see above). T05 done.
- Codex T09 check on Linux used the installed Strands provider with simulated HTTP streaming, timeout and retry. No Qwen outputs or live latency measured here. The Cloud proxy denied the Hugging Face model fetch (HTTP 403).
- Codex T07/T10 on Linux exercised the bundled Silero model with silence. Synthetic PCM plus a deterministic recognizer drove the WebSocket, real rules, SQLite, clip consent and reopen tests. No microphone accuracy or demo timing claimed.
- Codex integrated Linux check, Python 3.13.5. The real SQLite rules pipeline passed 12/12 smoke transcripts (10 direct, two expected clarifications), 5/5 controls and 6/6 pitfalls. No unexpected recipe write in those 23 text cases. Previously three unrelated-speech cases stayed pending. These counts are for text only.
- Chromium exercised synthetic WAV replay through the AudioWorklet with a deterministic recognizer. The separate WebSocket rehearsal used simulated recognizer and agent outputs, including the quiet interval and cue playback after restart. No consented 12-clip set or local Qwen/Whisper weights were available in this environment.

### Halwa delivery check, 20 Dec 2026
- Linux x86_64, Python 3.13.5. A separate source extraction installed 79 packages from the local cache and passed 161 tests, Ruff and mypy. Text cases produced 21 direct outcomes and two expected clarifications across 23 cases.
- Chromium exercised phone and laptop layouts. Simulated recognition covered microphone denial, track release, pause and resume, replay and opt-in playback after process restart. These tests used no personal recordings. See [build status](BUILD-STATUS.md) for model and human gates.

### Cookbook update
- The owner requested interface localization and approved the seven kitchen photographs for the public PR. This extends the presentation scope only. A saved cover is local metadata, separate from the recipe journal.
- Fresh Linux extraction at a09e213 installed 80 cached packages. All 165 tests passed. Ruff, mypy and Chromium smoke passed. Automated axe checks found no violations on the tested screens. Speech models, human usability and assistive technology still require live checks.

### Recording import
- PR #13 merged. The recording update adds PyAV decoding, local speech intervals, review, opt-in playback and independent corrected copies. See [build status](BUILD-STATUS.md) for the real Whisper tests and unresolved accuracy issues. The separate test conversion stays outside the repository. The default downloader remains pinned.

### Recipe PDF · 20 Dec
- The owner requested PDF export. Saved recipes use the local Typst template and the web cookbook’s translations and fonts. Rerun the requirements installation on existing machines. Downloaded copies are outside the app’s deletion scope.

### Household release · 20 Dec
- PR #14 merged. The next release adds explicit written drafts, microphone language selection, recipe search and local service management. The launcher runs a disposable end-to-end check before startup. Keep the data directory private and use the same path after upgrades.
- The Linux CPU runtime archive for llama.cpp build 13368 was verified against its published SHA-256. Real Qwen execution still needs the pinned weights. See BUILD-STATUS.md for the voice and SDK evidence.

### Local model integration · 20 Dec

Linux CPU, four CPUs of quota, build `023a63a`. The app used Strands with llama.cpp b13368 and the pinned Qwen3.5-4B Q4_K_M weights. A separate initial evaluation before the targeted context changes returned 18 correct, one clarification and four misses. All four disagreements were held for review. No wrong write was scored. These cases informed development.

| Final text evaluation | Cases | Correct | Expected clarification | Missed | Invalid | Wrong write |
|---|---:|---:|---:|---:|---:|---:|
| Smoke | 12 | 10 | 2 | 0 | 0 | 0 |
| Controls | 5 | 5 | 0 | 0 | 0 | 0 |
| Pitfalls | 6 | 6 | 0 | 0 | 0 | 0 |

`python -m scripts.evaluate --agent-port 18789` ran against an already loaded service. The first case took 4,958 ms. For the remaining 22 the median was 5,039.5 ms, p95 was 9,420 ms and maximum was 13,492 ms. These are wall times per text case, including all turns. The automated test suite overlapped part of the run. The 23 cases are development checks. They do not measure microphone accuracy, speed on the demo laptop or unseen recordings.

A 390 px Chromium sample replay showed the model selecting e1 from e1 and e2. The guard and reducer accepted the single correction and the interface kept the cue before milk after save and reopen. See [build status](BUILD-STATUS.md) for model provenance, audio checks and remaining work.

### Varun's Mac review · 20 Dec 2026

Tested `a23960d` before the T07 speech filter on Apple M5, 16 GB, Python 3.13.18, Whisper Small CPU INT8 and Strands 1.70.0 with llama.cpp b13368 and Qwen3.5-4B Q4_K_M. Demo laptop checks remain separate.

- **T07/T10 live microphone failed.** In one Hindi run the app captured nine phrases. It held two additions for review and split the correction into four phrases. Only milk entered the recipe, with quantity unspecified. Without a carrot step there was no readiness question. Speech end to visible response took a median of 3,551 ms and a maximum of 4,547 ms. Only 3/9 responses met the three-second target. No audio was retained. T08 still needs the 12 consented clips.
- **T09 sample text replay passed.** In Chromium the agent selected the original ghee entry and the reducer changed 2 to 2½ chamach once. Carrots stayed unchanged. The cue and history survived save and reopen. The correction took 1,355 ms of agent time.
- **T24 text evaluation.** `python -m scripts.evaluate --agent-port 8787` took 1,188 ms for the first case. The remaining 22 had a median of 1,028 ms and maximum of 1,688 ms. In control 2 the model proposed an unsupported amount and omitted the onion readiness cue. Validation blocked the write in the suite and 3/3 isolated retries.

| Strands text | Cases | Correct | Expected clarification | Missed | Invalid | Wrong write |
|---|---:|---:|---:|---:|---:|---:|
| Smoke | 12 | 10 | 2 | 0 | 0 | 0 |
| Controls | 5 | 4 | 0 | 1 | 0 | 0 |
| Pitfalls | 6 | 6 | 0 | 0 | 0 | 0 |
