# references/: verified sources inside the repo

Agents read these instead of searching the web. Treat them as read-only. If a source goes stale, add a dated note here. Do not edit the source file.

## Team documents (priority order when they disagree)

| File | What it is | Priority |
|---|---|---|
| `TEAM-FREEZE.html` | Frozen halwa scope, correction and cue rules, data shape, gates, fallback order, honesty labels, README note | 1, wins on scope |
| `Baseline-Build-Guide.md` | Model choice per stage, how to run the baseline prototype, measured results, when to tune | 2, wins on measured numbers |
| `baseline-pitfalls.csv` | Adversarial cases that broke the baseline (negation, hypothetical) | Regression fixtures |
| `../docs/miraaz/Miraaz-Service-Plan.md` | Local-first services, cost, scheduling, BFS vs topological replay | 3, runtime choices |
| `../docs/miraaz/Miraaz-Agent-Handoff.md` | Full product spec, cooking knowledge, graph design, fixtures A and B | 4, background and parked features |
| `../docs/miraaz/Miraaz-Comparison.md` | Competitor comparison | Positioning |
| `../docs/miraaz/Miraaz-Research.pdf` | Research notes | Background |
| `../docs/design.html` | Design and workflow page (private Claude artifact copy: https://claude.ai/artifact/EjKh9BJNPBNsLkY38uLPeA) | Overview |

The baseline prototype code is in the owner's local `Miraaz-Handoff/baseline/Miraaz-Model-Trials/` folder. It is not in git yet. See `DECISIONS.md` D-009.

## External sources (links checked by the team on 19 Dec; recheck rules before submitting)

### Event
- Brief and judging: https://www.wemakedevs.org/aws/winter
- Rules: https://www.wemakedevs.org/aws/winter/rules

### AWS
- Strands Agents release: https://aws.amazon.com/blogs/opensource/introducing-strands-agents-an-open-source-ai-agents-sdk/
- Strands Ollama provider: https://strandsagents.com/docs/user-guide/sdk/model-providers/ollama/
- Strands structured output: https://strandsagents.com/docs/user-guide/sdk/agents/structured-output-behavior/
- Transcribe streaming language ID: https://docs.aws.amazon.com/transcribe/latest/dg/lang-id-stream.html
- Transcribe languages: https://docs.aws.amazon.com/transcribe/latest/dg/supported-languages.html
- Transcribe pricing: https://aws.amazon.com/transcribe/pricing/
- Bedrock pricing: https://aws.amazon.com/bedrock/pricing/

### Models and libraries
- faster-whisper: https://github.com/SYSTRAN/faster-whisper
- Silero VAD: https://github.com/snakers4/silero-vad
- SraVaani 1.5 (gated): https://vaani.iisc.ac.in/models/sravaani-1.5
- Qwen3 4B on Ollama: https://ollama.com/library/qwen3:4b
- Ollama structured outputs: https://docs.ollama.com/capabilities/structured-outputs
- SQLite WAL: https://www.sqlite.org/wal.html
- Python graphlib: https://docs.python.org/3/library/graphlib.html

### Recipe variation (reference data, never the cook's fact)
- H1 Dassana: https://www.vegrecipesofindia.com/gajar-halwa-recipe-gajar-ka-halwa/
- H2 Hebbars: https://hebbarskitchen.com/GAJAR-KA-HALWA-RECIPE-CONDENSED-MILK/
- H3 Swasthi: https://www.indianhealthyrecipes.com/carrot-halwa-recipe-gajar-ka-halwa-recipe/
