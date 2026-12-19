# Miraaz | Model trials and implementation kit

Start with `Miraaz-Build-Guide.md`. The code is a Python development kit. The speech adapters require separately installed models and consented audio.

## Reproduce the counts with standard Python 3.11 or 3.12

```bash
python3 -m unittest
python3 score.py
python3 compare.py
python3 noise_check.py
python3 stress.py
python3 pitfalls.py
```

The score scripts refresh the matching CSVs from included outputs. No model weights are needed. The raw logs identify cases with a zero-based array index. CSV case numbers start at one.

- `results.csv` contains all 198 decisions, including 20 familiar prompts per model. `ablation.csv` adds model fallback after evidence rules. Filter to `miraaz_fresh` and `miraaz_halwa` for the 46 new cases per model. The test includes 25 ordinary updates, 9 corrections and 12 no-change cases. All require the exact pair of fields and superseded IDs. Invalid or missing outputs count as failures. A value that exactly repeats the state is omitted from the proposed update. A correction is linked to the last field owner in code. A plan becoming complete is a progression. A correct no-change case counts in the numerator and denominator.
- `decisions.py` gives the model a task-specific action vocabulary. Output is constrained by GBNF. One action is allowed per turn, with a dedicated combined split. A request contains only the current quote and the correct prior state. A chosen form takes precedence over the pan action. Numeric equality treats 2 and 2.0 as equal. The onion engine validates candidate commits. The halwa benchmark validates action types and exact dictionaries. The separately implemented halwa CLI is a small in-memory renderer. The test makes no claim about broad cooking knowledge, vision, planning or long conversations.
- The simpler screening column suppresses some unsupported mixer claims, questions, uncertainty, future acts and ranges. `evidence.py` was written separately using the task schema and the 20 familiar prompts, without access to the 46 new rows or predictions. `compare.py` routes matching phrases first and uses the screened model output only on unmatched inputs. This was a development experiment after initial 4B results, with no weight training. The reference cases were AI-written. They are small and naturally resemble their action vocabulary. Treat all included examples as development material going forward.
- `pilot/` preserves an abandoned batch configuration and its two Qwen 4B responses. It repeatedly emitted skip on the familiar prompts. For all final comparisons every utterance was isolated, with only a static system prefix cached. The single-turn prompt was adapted after the batch pilot. The new dataset and action vocabulary were already available when moving to single-turn inference. This is an exploratory comparison. The test labels are never in the model input.
- `small.csv` is a copy of an earlier Whisper Small transcription run, Hindi fixed, CPU INT8, no food hint, beam 1. Twelve short Hindi scripts were synthesized with two Piper voices in quiet and simulated noise at 10 dB SNR. `noise.csv` contains the rules-only sensitivity check. `stress-4b.csv` uses the hybrid method. The reference and actual transcripts share the same correct history. `stress-4b.jsonl` contains only fallback calls. Repeated clips are correlated. A clean script appears four times. This replay does not run SraVaani or a competing product. No recordings or third-party model weights are bundled.
- `pitfalls.csv` contains deliberately selected failures and one control. They were chosen after inspecting the behavior. Do not pool them into accuracy estimates.
- `recordings.csv` is a blank template for collecting recognized transcripts for the 46 new prompts. Make a copy per recognizer. Preserve clip and speaker IDs across copies. Blank transcriptions count as errors. For new speakers each clip ID must be unique within that speaker. Use `python replay.py 4b sravaani.csv sravaani-scored.csv` after installing the text model. Do this on saved transcripts only. The replay never passes the script column into a model. It tests known prior histories. Separate free-form sessions are required to measure cumulative error.

## Repeat local inference

Use a fresh copy of the extracted directory because the run commands recreate the JSONL logs. `weights.json` contains the exact file sizes, download URLs and expected SHA-256 values. All three local runs used 4-bit Q4_K_M GGUF files, CPU, llama-cpp-python 0.3.38, greedy decoding, seed 19, no reasoning output, one request per case and the same action grammar per dish. Responses can differ by runtime and quantization. No GPU is required for this test.

```bash
python -m pip install -r requirements.txt
python download.py 4b
python run.py 4b
python score.py 4b
python compare.py 4b
python stress.py 4b --run
python smoke_strands.py
```

Repeat the model download and `run.py` calls with `gemma` or `9b` for those alternatives. `score.py` and `compare.py` without arguments compare all three. See `freeze.txt` and `compare.freeze` for fingerprints of the evaluation source. `run.py` calls llama.cpp directly to isolate the model. `smoke_strands.py` tests a separate local Strands path. Check the log before recording the demo. The unit tests for voice use simulated inputs and model doubles. They do not measure speech accuracy or guarantee that the speech dependencies are installed.
