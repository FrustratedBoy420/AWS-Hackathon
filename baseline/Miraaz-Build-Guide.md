# Miraaz | What to build for AWS Winter Hacks

19 December 2026 · Engineering handoff for Shreyash and Mridul

**Ship the gajar ka halwa demo first.** Let the cook narrate in Hindi or Hinglish. Keep listening when the system is busy. Show one live recipe card, a short history of corrections and one question at a natural pause. The onion example is the second demo for showing branching.

## Which model goes where

| Stage | Choice | Implementation |
| --- | --- | --- |
| Microphone | Browser AudioWorklet or local sounddevice | Capture 16 kHz mono PCM16. Keep the capture thread independent of decoding. Ask consent and display the recording state. |
| Worker 1, speech boundaries | Silero VAD | Feed 512 samples at a time. Start with 160 ms of pre-roll and 480 ms of trailing silence. Tune these on the demo mic, especially pauses inside corrections. |
| Worker 1, Hindi and Hinglish | SraVaani 1.5 | Transcribe final utterances in a background worker. Keep Hindi and English in the script produced. Tag each segment with session, sequence number and timestamps in the app. |
| Central orchestrator | Python FIFO, one writer per session | Collect completed utterances in order. Keep recognition and language inference off the capture thread. On revision conflicts, recompute against the latest state. |
| Worker 2, understanding | Evidence rules → Qwen3.5-4B Q4_K_M via AWS Strands | Detect exact quantities, portions, plans and obvious questions. For unmatched text, send one utterance and current facts to a tool-free Strands agent. A grammar limits its output to a known action and optional number. |
| Context research | Small, reviewed recipe library | Select the dish at the start. Index methods by dish, ingredient and role. Start with JSON lookups. Add SQLite FTS5 when free-text search helps. A reference suggests possibilities and never proves what the cook did. |
| Worker 2, graph expansion | Python dependency graph | Group methods that share downstream steps and texture. Keep slices and cubes together when both are blended later. Keep paste separate if grinding happens before frying. A garnish portion is a separate physical batch. |
| Worker 3, evidence and replay | Python validators, SQLite event log, BFS and topological order | Reject stale writes, preserve the quote, assign correction IDs in code, then recalculate affected descendants. Show unknown quantities as open. A range stays a range in review. |
| Clarification | AWS Strands + the same Qwen 4B | Give it the unresolved questions and confirmed draft. Let it select one allowed question. Ask at a pause or after cooking. The agent has no write permission. |
| Final recipe | Deterministic renderer | Order the confirmed facts by cooking dependencies. Display the cue before the action even if the cook remembered it later. Show any unconfirmed quantity separately. |
| Optional sound | YAMNet | Tee the original audio before VAD. Log possible appliance activity as weak evidence. A mixer sound does not establish what was in it. |
| Optional photo | Qwen3.5-4B with vision support | Use a vision runtime and matching visual encoder. Look for visible garnish or texture. A smooth gravy cannot establish if the onion went in as paste. The benchmark GGUF path is text-only. |

All proposed core inference can run locally without a per-call service fee. Hardware, electricity and optional cloud resources still cost money. SraVaani requires model access. The AWS open-source contribution is the Strands agent for unresolved updates and choosing a clarification. Show it in the recording. The supplied event description allows AWS open-source projects. AWS deployment is optional under that description.

## Run the code

Extract `Miraaz-Model-Trials.zip`, open its folder and start with Python 3.11 or 3.12. The following commands need no model download or AWS account.

```bash
python3 -m unittest
python3 kitchen.py --demo --dish halwa
python3 kitchen.py --demo --dish onion
python3 score.py
python3 compare.py
python3 stress.py
```

The demos replay scripted phrases with automatic approval. To test your own sentences, omit `--demo` and approve each proposed edit as the developer. This is intentionally a review console. In the mobile UI show a provisional card, combine uncertain edits and ask the cook only about consequential gaps.

### Enable local Qwen and AWS Strands

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python download.py 4b
python smoke_strands.py
python kitchen.py --dish halwa --llm --strands
```

`download.py` fetches a public 2.74 GB quantized model and checks the digest in `weights.json`. If your platform lacks a wheel, use the llama-cpp-python CPU build for that platform. A custom Strands provider in `local_agent.py` uses the local checkpoint for both tasks. It needs no model API key. `--llm` enables action selection on unresolved text. `--strands` enables question selection. The pure rules demo alone does not exercise the SDK.

Try saying the following, in this order.

1. “Gajar ek kilo thi.” The card shows 1 kg of carrots.
2. “Do chamach ghee liya tha.” The card shows 2 spoons of ghee.
3. “Nahi, dhai chamach ghee liya tha.” Replace the earlier quantity with 2.5. The two amounts must never be added together.
4. “Doodh baad mein daalenge.” Milk is planned. A later “Ab doodh daal diya” completes the action.
5. “Meri nishani ye hai ki doodh daalne se pehle gajar ekdum naram ho jaye.” Insert the softness cue before the milk step. This tests model fallback in the supplied code.

### Add speech after the text replay works

Get [SraVaani 1.5](https://huggingface.co/ARTPARK-IISc/SraVaani-1.5) with the publisher's access conditions. Follow the [IISc instructions](https://vaani.iisc.ac.in/models/sravaani-1.5) to install the dependencies for that checkpoint. Save a reviewed local copy, including its model code. `connect.py` enables custom model code from this local folder. It does not fetch the checkpoint. Review that code before enabling it.

```bash
python -m pip install silero-vad sounddevice transformers torch torchaudio
python connect.py --dish halwa --model-dir ./SraVaani-1.5 --wav sample.wav --llm --strands
python connect.py --dish halwa --model-dir ./SraVaani-1.5 --mic 60 --llm --strands
```

Use a 16 kHz mono PCM16 WAV. Use `--mic 60` only with permission. It captures for 60 seconds and asks a reviewer before updates. Install PortAudio if your OS needs it. `voice.py` creates a temporary segment WAV for the recognizer and removes it on normal completion or a Python exception. A background producer continues to collect voice while the reviewer checks a proposal. For long sessions add bounded spooling, visible backlog and dropped-audio warnings, and a stop button. The sample queues are unbounded. It is designed for short demos.

### Connect the rest of the application

- Reuse the starter interface as a view over the session. Stream the capture frames to the Python worker over a WebSocket. Store an immutable transcript record for every segment, including unresolved ones. Keep it separate from accepted cooking actions. The supplied CLI holds drafts in memory by default. The onion engine also accepts a SQLite path.
- Keep the writer deterministic. Bind a correction to the current field owner and show it for review. Never overwrite a portion based on a similar-sounding ingredient. A statement about a different dish, another cook, a hypothetical or a negation needs extra care.
- For “teen ya chaar pyaaz” store the verbatim quote and the interval [3, 4] in the pending list. The included integer-only onion reducer abstains. Interval persistence is an integration step. If the split is consequential, ask “Birista ke liye kitne pyaaz alag rakhe the?”
- For four onions with one reserved and all the others in the gravy, compute three in gravy. When the gravy changes from paste to cubes, correct only the gravy form. Keep the thin-sliced garnish and original total intact.
- After the live loop is reliable, add dish lookup, sound and photo evidence one at a time. The kit contains illustrative onion method templates and a small halwa state machine. Full recipe retrieval, YAMNet, image inference and the mobile UI remain separate work.

## Measurements and limits

The old 75% was 15/20 exact updates after development checks. Changing the prompt and output representation makes a direct before-and-after claim inappropriate. The new comparison used 46 separate AI-written utterances with known correct histories, 30 about butter chicken onions and 16 about halwa. Each model received the same text, action grammar, prior values and decoding settings. Python supplied the previous claim ID using its state. No fine-tuning was done.

| Checkpoint | Action selection | Basic checks | Rules first, model fallback | Corrections with rules | GGUF |
| --- | ---: | ---: | ---: | ---: | ---: |
| Qwen3.5 4B | 34/46 | 35/46 | 45/46 | 9/9 | 2.74 GB |
| Qwen3.5 9B | 38/46 | 38/46 | 45/46 | 8/9 | 5.68 GB |
| Gemma 4 E4B IT | 34/46 | 36/46 | 44/46 | 9/9 | 4.98 GB |

The rules handled 36 of 46 cases correctly. Simply skipping every other case scored 37/46 because one of the remaining cases genuinely needed no change. Qwen 4B got 9 of those 10 remaining decisions right. It missed the two reserved onions in a sentence that also assigned the rest to gravy. The result measures a small fixed vocabulary of single updates, including one combined split action. It does not measure whole recipes, speech recognition or autonomous tracking of long sessions. A single new case changes the percentage by about 2.2 points.

**Speech stress check.** On a different set of 12 short scripts repeated across two synthetic voices and two sound conditions, rules plus Qwen 4B scored 48/48 on the reference text and 36/48 on the actual Whisper Small transcripts. All four transcribed versions of the ghee correction failed. That 75% is a different measurement from the original 15/20. SraVaani was not run. Its model access is gated. The voice adapter was tested only with simulated inputs.

**Counterexamples.** “Do chamach ghee bilkul nahi daala tha” incorrectly produced two spoons. “Agar chaar pyaaz lete toh swaad badal jaata” incorrectly produced four onions. These are two examples from a separate, deliberately adversarial inspection in `pitfalls.csv`. Treat negation, hypotheticals, reported speech and other batches as review triggers. The 45/46 result cannot justify applying every proposal automatically.

**AWS check.** The real Strands SDK and local Qwen 4B selected a birista question in 7.69 seconds including initial model loading. They then extracted a softness cue in 6.13 seconds and the graph displayed it before milk. This was a two-call CPU check on text. The 46-case benchmark used llama.cpp directly. Run inference in the background and mark pending updates, as the measured delay is noticeable.

## How to decide whether to tune

1. First record consented, natural kitchen sessions across different cooks, dishes, phones, pauses and background noise. Save independently checked transcripts and the correct actions. Hold out entire cooks and sessions before tuning. The 46 supplied prompts are a regression suite once the team has seen them.
2. Run each evaluation twice, once with the checked transcript and once with SraVaani output. Compare exact edits, correction targets, amount and unit errors, unsupported additions, unresolved facts and the delay from speech end to the draft. A missing clip or skipped required action counts as a miss.
3. If a failure is already in the transcript, investigate segmentation, recognition or clarification. If a correct transcript is repeatedly misinterpreted, train a QLoRA adapter on the original Qwen3.5-4B instruction checkpoint using previous state and spoken text as input and the approved action as target. Include near-identical positive and negative statements. Export and remeasure the quantized version. Avoid training on the evaluation scripts.
4. Use 90–95% as a target for exact updates on unseen real audio. Also score complete sessions with each model's own past decisions, and publish the number of interventions needed. A target reached after correction should be reported separately from first-pass accuracy.
5. To test outperformance, send identical consented recordings through [Haath ka Swaad](https://github.com/vimla01/recipe-ghost) and Miraaz. Judge comparable final facts, wrong additions and human edits. Then show time to correct a live mistake as a separate capability. Testing Gemma under Miraaz's prompt does not evaluate the competing product.

## Three-minute recording

Open with why this winter recipe matters to the family. Show “do” changing to “dhai” with the earlier quote still accessible. Reveal the late milk cue moving before the milk step. Show Strands selecting a clarification and the cook responding. End with the resulting recipe card and the exact scope of the numbers. Keep an uninterrupted real capture in the video.

### Implementation references

[Silero VAD](https://github.com/snakers4/silero-vad) · [SraVaani](https://vaani.iisc.ac.in/models/sravaani-1.5) · [Qwen 4B](https://huggingface.co/Qwen/Qwen3.5-4B) · [Qwen 9B](https://huggingface.co/Qwen/Qwen3.5-9B) · [Gemma](https://huggingface.co/google/gemma-4-E4B-it) · [AWS Strands](https://aws.amazon.com/blogs/opensource/introducing-strands-agents-an-open-source-ai-agents-sdk/) · [YAMNet](https://github.com/tensorflow/models/tree/master/research/audioset/yamnet) · [QLoRA](https://huggingface.co/docs/peft/developer_guides/quantization)
