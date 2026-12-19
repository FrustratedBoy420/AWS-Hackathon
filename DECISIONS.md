# DECISIONS.md: technical decisions and iteration log

Each decision has a status: **Agreed** (owner endorsed, keep it), **Proposed** (default, change with a reason), **Experiment** (needs measurement before any claim) or **Superseded**. Add new entries at the bottom. Never delete an entry: mark it Superseded and link the replacement.

| ID | Date | Decision | Status | Why | Source |
|---|---|---|---|---|---|
| D-001 | 19 Dec | Microphone only. No camera, no staged photos. At most one optional final photo, parked for now. | Agreed | "No, no grandma is going to do that." | Handoff § 1 |
| D-002 | 19 Dec | The listener is always active during a started recording and never waits on reasoning. | Agreed | Founder: one worker always actively listening. | Handoff § 4 |
| D-003 | 19 Dec | Demo dish is gajar ka halwa. Butter chicken is parked. | Agreed | Winter theme. One complete path beats two partial ones. | TEAM-FREEZE |
| D-004 | 19 Dec | Model proposes a typed operation. Deterministic code validates and commits. | Agreed | Model errors must never corrupt state. | Service plan, freeze |
| D-005 | 19 Dec | AWS contribution is Strands Agents running locally. Bedrock is fallback only, with approved access and budget. Transcribe is optional. | Proposed | Allowed by the rules. No metered cost. | Service plan |
| D-006 | 19 Dec | Ordered step list plus append-only revision log, not a general dependency graph, for this demo. | Proposed | Enough for the 7-line demo. The graph is in the handoff for later. | TEAM-FREEZE |
| D-007 | 20 Dec | No model training this weekend. Fine-tune (QLoRA on Qwen 4B) only after the event, and only if correct transcripts are repeatedly misread. | Agreed | Baseline: rules plus Qwen got 45/46 on text. Failures come from ASR. | Baseline build guide, service plan |
| D-008 | 20 Dec | Fix ASR first, without training: compare Whisper with a kitchen-word prompt, SraVaani 1.5, and Amazon Transcribe hi-IN, on the same 12 clips. | Proposed | All four transcribed ghee corrections failed with Whisper Small. | Baseline build guide |
| D-009 | 20 Dec | Build on the baseline prototype (`engine.py`, `kitchen.py`, `voice.py`, `local_agent.py`) and do not restart from zero. | Proposed | It already has tests, Strands wiring and measured results. Created inside the build window. | Baseline folder |
| D-010 | 20 Dec | ~~Use Python 3.11 or 3.12 venv.~~ Superseded by D-014. | Superseded | Wheel availability for ctranslate2 and llama-cpp. | Machine check |
| D-011 | 20 Dec | Rules run first. The model is only called for text the rules do not match. Negation, hypotheticals and reported speech trigger review, not auto-apply. | Proposed | Measured 36/46 rules, 45/46 combined. Two known adversarial failures. | Baseline pitfalls.csv |
| D-013 | 20 Dec | Use the latest PyPI releases as minimums (`>=`) now; pin exact versions after the first green smoke test. | Proposed | Owner asked for latest versions. Pinning keeps the demo reproducible. | requirements.txt |
| D-014 | 20 Dec | Use a Python 3.13 venv. faster-whisper's built-in Silero VAD (`vad_filter=True`) replaces the separate `silero-vad` package. Ollama is the local model runtime; llama-cpp-python is skipped on Windows. | Proposed | 3.13 installs all wheels cleanly (ctranslate2 4.9.4). Avoids a torch download and a C++ build. | Setup run 20 Dec |
| D-012 | 20 Dec | Cue question rule is general (transition word plus prior cooking state with a readiness dependency), not a hardcoded milk prompt. | Agreed | Freeze. Control fixtures must prove it. | TEAM-FREEZE |

## Open questions for the owner

- Q-1: Which ASR to test first: Whisper with prompt, SraVaani, or Transcribe? (D-008)
- Q-2: Clip policy: save only cue clips, or all utterance clips?
- Q-3: Who is the cook in the video, and is there separate consent for public audio?
- Q-4: Who owns each timeline row?

## Iteration log

- 20 Dec 00:41: design page drafted with a fresh-build module layout. Superseded in part by D-009 (reuse the baseline).
