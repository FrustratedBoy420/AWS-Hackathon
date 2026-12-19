# references/: verified sources inside the repo

Agents read these instead of searching the web. Treat them as read-only. If a source goes stale, add a dated note here. Do not edit the source file.

## Team documents (priority order when they disagree)

| File | What it is | Priority |
|---|---|---|
| `TEAM-FREEZE.html` | Frozen halwa scope, correction and cue rules, data shape, gates, fallback order, honesty labels, README note | 1, wins on scope |
| `contracts/proposal.schema.json` | The five tagged proposal ops (add, correct, answer, clarify, no_change) from the owner's implementation pack. Adopted by DECISIONS.md D-018. | 2, wins on the proposal shape |
| `contracts/cases.json` | The 5 demo lines, the cue question, the 12 smoke cases and 5 controls, from the owner's pack. Synthetic text, no recordings. | 2, test inputs for fixtures and the 12-clip smoke test |
| `Baseline-Build-Guide.md` | Model choice per stage, how to run the baseline prototype, measured results, when to tune | 3, wins on measured numbers |
| `baseline-pitfalls.csv` | Adversarial cases that broke the baseline (negation, hypothetical) | Regression fixtures |
| `../baseline/` | The baseline prototype itself: code, tests, fixtures and result logs, copied byte-exact on 20 Dec (D-020) | Source of measured numbers |
| `../docs/miraaz/Miraaz-Service-Plan.md` | Local-first services, cost, scheduling, BFS vs topological replay | 4, runtime choices (see stale notes) |
| `../docs/miraaz/Miraaz-Agent-Handoff.md` | Full product spec, cooking knowledge, graph design, fixtures A and B | 5, background and parked features |
| `../docs/miraaz/Miraaz-Comparison.md` | Competitor comparison | Positioning |
| `../docs/miraaz/Miraaz-Research.pdf` | Research notes | Background |
| `../docs/design.html` | Design and workflow page (private Claude artifact copy: https://claude.ai/artifact/EjKh9BJNPBNsLkY38uLPeA) | Overview |

### Owner pack that is not in git

The owner's local folder `Miraaz-Handoff/Miraaz/` (beside this repo, untracked) also holds `START-HERE.md`, `PRD.md` (screens and requirements R1–R11), `TECHNICAL.md` (build contract: capture, reducer, persistence, API) and `DELIVERY.md` (milestones, test groups, scorecard). START-HERE says these root documents supersede older implementation advice. They are not in git yet. Only Claude on Mridul's laptop can read them. Whether to add them is open question Q-8 in DECISIONS.md. The pack also says to keep the handoff private (Q-5, task T26).

## Stale notes (dated; the source files are unchanged)

- **20 Dec, service plan:** `ollama pull qwen3:4b`, the `OllamaModel` snippet and "Python 3.11+" are superseded. The runtime is llama.cpp `llama-server` with the baseline's Qwen3.5-4B Q4_K_M GGUF (D-015), and the venv is Python 3.13 (D-014). Its "DECISION NEEDED" items are answered: H1 by D-005 (local Strands), M7 by D-016 and D-017. H2 waits for the rules quote (T25).
- **20 Dec, handoff:** Transcribe as the AWS proof, React or Next.js, Bedrock, DynamoDB, S3, Amplify, Polly, YAMNet, RAG, the hypothesis graph, butter chicken and the photo are parked by the freeze. Its question M2 (one-utterance or two-utterance correction) is answered by `contracts/cases.json`, which tests the named, short and joined forms. Its question M1 (which storyboard) follows the freeze and PLAN.md Phase 6.
- **20 Dec, baseline build guide:** "Python 3.11 or 3.12" and the llama-cpp-python install are stale for this repo. The baseline's 18 tests pass on Python 3.13 with `-X utf8`. Without it, 2 fail on Windows (MEMORY.md). The 45/46 result used a one-word action grammar on 46 written single utterances. It does not measure the new JSON proposal, the step model or speech.
- **20 Dec, comparison:** its one promise is about the grinder (butter chicken). The freeze replaced it with the halwa ghee correction and the milk cue.

## External sources (links checked by the team on 19 Dec; recheck rules before submitting)

### Event
- Brief and judging: https://www.wemakedevs.org/aws/winter
- Rules: https://www.wemakedevs.org/aws/winter/rules

### AWS
- Strands Agents release: https://aws.amazon.com/blogs/opensource/introducing-strands-agents-an-open-source-ai-agents-sdk/
- Strands llama.cpp provider (used, D-015): https://strandsagents.com/docs/user-guide/sdk/model-providers/llamacpp/
- Strands Ollama provider (not used): https://strandsagents.com/docs/user-guide/sdk/model-providers/ollama/
- Strands structured output: https://strandsagents.com/docs/user-guide/sdk/agents/structured-output-behavior/
- Transcribe streaming language ID: https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.html
- Transcribe languages: https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html
- Transcribe pricing: https://aws.amazon.com/transcribe/pricing/
- Bedrock pricing: https://aws.amazon.com/bedrock/pricing/

### Models and libraries
- llama.cpp releases (build b13368 = v1.2.0, checked 20 Dec): https://github.com/ggml-org/llama.cpp/releases/tag/b13368
- Qwen3.5-4B GGUF (Apache-2.0, not gated, checked 20 Dec): https://huggingface.co/unsloth/Qwen3.5-4B-GGUF
- faster-whisper small (MIT, not gated, checked 20 Dec): https://huggingface.co/Systran/faster-whisper-small
- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- Silero VAD: https://github.com/snakers4/silero-vad
- SraVaani 1.5 (gated): https://vaani.iisc.ac.in/models/sravaani-1.5
- Qwen3 4B on Ollama (not used): https://ollama.com/library/qwen3:4b
- SQLite WAL: https://www.sqlite.org/wal.html
- Python graphlib: https://docs.python.org/3/library/graphlib.html

### Recipe variation (reference data, never the cook's fact)
- H1 Dassana: https://www.vegrecipesofindia.com/gajar-halwa-recipe-gajar-ka-halwa/
- H2 Hebbars: https://hebbarskitchen.com/GAJAR-KA-HALWA-RECIPE-CONDENSED-MILK/
- H3 Swasthi: https://www.indianhealthyrecipes.com/carrot-halwa-recipe-gajar-ka-halwa-recipe/
