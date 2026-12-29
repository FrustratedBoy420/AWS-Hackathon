# Miraaz

Miraaz keeps a recipe while a cook explains gajar ka halwa in Hindi, English or Hinglish. A late correction can change the ghee from 2 to 2½ chamach while keeping the carrots untouched. After a pause, Miraaz asks how the cook knew it was time to add milk. The amount stays unspecified unless spoken.

This is a single-machine prototype. Typed input and sample text replay work without model downloads. Live microphone and WAV replay need local Whisper weights. The optional agent uses the open-source AWS Strands SDK with a local llama.cpp server. No AWS credentials or paid inference are required.

## Use Android

[Build and connect the Android client](android/README.md) for a USB-connected laptop, a compatible private HTTPS service or offline sample browsing. The laptop runs the speech and recipe models. The public demo only serves sample recipes.

## Deploy on AWS

The [DevOps runbook](deploy/aws/README.md) covers a private EC2 pilot with encrypted storage and a separate public CloudFront sample demo. Use the cloud release package for the pilot so the browser shows where the cookbook is stored.

## Deploy the local app

From a checkout or extracted release with Python 3.13, run `python3.13 deploy/install.py` on Linux or `py -3.13 deploy/install.py` on Windows. This sets up the environment, downloads and verifies the local models, launches llama.cpp, warms the services and checks the sample correction, cue, restart and exports. Open <http://127.0.0.1:8765/> after startup.

Choose `--mode voice` for Whisper with rules or `--mode text` for a laptop without models. Use `--check-assets` to inspect a prepared machine offline without making changes. Use `--check` to run setup and the startup trial, then exit. See [deployment, service management and recovery](deploy/README.md) for offline startup, private storage, the optional Linux user service and the verification procedure. Package the committed app with `python scripts/package_release.py ../Miraaz-release.zip` using a new output filename.

## Import audio

With Whisper enabled, choose **Import a recording** in the recipe book. Review the timestamped transcript, play retained voice clips and correct a separate text copy if needed. [Recording setup and verification](docs/RECORDINGS.md) covers phone files, offline setup, privacy, cancellation and testing. The explicit recording language is separate from the screen language.

## Run the text demo

From the project root with Python 3.13, use Bash on Linux or macOS.

```bash
python3.13 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
MIRAAZ_PORT=8765 python -m server.app
```

On Windows use PowerShell.

```powershell
py -3.13 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
$env:MIRAAZ_PORT = "8765"
python -m server.app
```

Open the loopback address printed by Uvicorn in a browser on the same computer. Choose **Record a recipe** → **Sample text replay** → **Start**. Wait about 37 seconds for the last line. Watch ghee change from 2 to 2½ chamach and check that the carrots stay unchanged. The readiness question appears after three quiet seconds and the answer appears before the milk step. Choose **Finish & review**, expand **Correction history & sources**, then **Save recipe**. Restart the app and reopen the card from **Recipe book**. Sample text has no audio.

In **Type lines**, use the cook lines from [the demo fixture](fixtures/halwa.json). Leave a pause after the milk instruction. Try **Skip** to leave the detail unresolved. For two possible corrections, pick a step during cooking or in review. A gap or unprocessed phrase requires **Save as incomplete**. Review and incomplete drafts survive restart until deleted. See [build status](BUILD-STATUS.md) for the measured results and outstanding live checks.

## Use the family cookbook

For an existing checkout, run `python -m pip install -r requirements-dev.txt` again in the activated environment to install the image, recording and PDF dependencies. Restart the app after updating.

- Choose **English**, **हिन्दी** or **اردو** in the header. The browser remembers your interface language. The original quotes stay intact. Switching languages does not change speech recognition.
- Use **Write a recipe** for precise instructions in your own words. Choose **Edit steps in a copy** on a finished capture to add, remove or reorder steps and enter amounts and cues directly. Review the new draft before saving. Original evidence and custom photos stay with the original.
- Search the book by dish name. Filter for saved recipes, drafts needing review or incomplete recipes. A saved incomplete recipe belongs to both saved and incomplete views.
- Open a saved recipe and choose **Add photo** or **Change photo**. Pick one of the seven kitchen photos or a still JPEG, PNG or WebP up to 8 MiB and 24 megapixels. The recipe book shows a thumbnail and the open recipe shows a full-width cover.
- A custom cover and thumbnail stay in the local database until replaced, removed or deleted with the recipe. The seven included photos are public app assets. Palak chicken and mutton nihari use matching default photos.
- Select **Download PDF** on a saved recipe. The A4 file uses the selected interface language, current cover, ingredients, corrected amounts and steps. Cooking cues stay in the cook’s words. Incomplete recipes carry a warning. Review the photo and quotes before sharing. Deleting the recipe leaves downloaded files on your device.
- Select **Cook step by step** for larger instructions. See the [design and accessibility notes](docs/COOKBOOK.md).

## Use local audio and the recipe agent

1. Run `python scripts/fetch_models.py whisper` for faster-whisper small. For the agent also run `python scripts/fetch_models.py qwen`. The script checks the pinned weight digests. Downloads require access to Hugging Face and its file hosts.
2. For the agent, run llama.cpp b13368 with the Qwen3.5-4B Q4_K_M GGUF in a separate terminal. On Windows, `python scripts/fetch_models.py llama` installs the pinned Windows binary at `tools/llama.cpp-b13368/llama-server.exe`. On Linux x64 the same command installs the CPU build at `tools/llama.cpp-b13368/llama-b13368/llama-server`. Use the full executable path in the example below if it is outside PATH.
3. Start the app with the desired flags. In PowerShell set each flag with `$env:NAME = "value"` before running the module. Omit MIRAAZ_AGENT to use rules alone. Omit MIRAAZ_ASR to use typed input or sample text only.

```bash
llama-server -m models/qwen3.5-4b/Qwen3.5-4B-Q4_K_M.gguf --host 127.0.0.1 --port 8787 -c 4096 -np 1 --reasoning off --no-webui
```

```bash
MIRAAZ_ASR=1 MIRAAZ_AGENT=1 MIRAAZ_LLM_PORT=8787 MIRAAZ_WARMUP=1 MIRAAZ_PORT=8765 python -m server.app
```

Warm-up runs a synthetic decoder sample and an agent greeting for the enabled stages before accepting input. It reports timings without creating a recipe. For **Live mic**, allow microphone access. For **Prerecorded audio replay**, choose a consented mono WAV of the cook alone, including natural pauses. Replay plays through the speakers and sends audio through the same worklet and speech pipeline. It stops automatically. Allow time for queued utterances to finish.

The browser sends 16 kHz mono PCM16 frames. Silero detects speech boundaries and faster-whisper transcribes the segments on CPU. When enabled, Strands proposes operations with a schema narrowed to the current recipe. Code checks the evidence and compares the proposal with an independent rules pass. Failed or conflicting proposals stay pending. Expand **How Miraaz decided** for the response, validation and timing. Only the reducer changes recipe steps. SQLite keeps the revision history.

## Consent and limitations

- Get consent before recording or replaying a voice. Text and session history persist in `data/miraaz.db`. Voice retention defaults to off. Opting in saves recognized speech segments, including earlier and corrected amounts, under `data/clips/cues/` and its `speech/` subdirectory. Playback is available in the step sources and on the cue. The app keeps local data unencrypted until deletion. Confirming **Delete** removes the recipe, history, decisions and audio from the app. Separately supplied WAV files and system backups are outside the app's control.
- Keep both services on loopback and use one app process per data directory. The browser gets a local cookie on loading the home page. Reload after a restart. This is a single household on a trusted machine with no account isolation. A long uninterrupted segment, a missing frame or a processing backlog can require restarting a session.
- Text fixtures and synthetic audio tests do not establish recognition accuracy, real model latency or successful microphone rehearsals. The full model path still needs testing on the intended laptop. See [measurement notes](MEMORY.md).

## Verification

```bash
python -m pytest -q
ruff check .
mypy server
python -m scripts.evaluate
```

The last command uses the rules pipeline with 12 smoke transcripts, five controls and six pitfalls. Add `--agent-port 8787` to evaluate the running local agent. Add `--clips data/clips` to evaluate consented 16 kHz mono PCM16 files named 01.wav through 12.wav with automatic or forced Hindi and with or without hotwords. Each file is one transcription request. This comparison does not test live endpointing. Reports show case IDs, outcomes and timings without printing speech. A missed case, invalid result or wrong write gives a nonzero exit code.

For an optional browser check, install Playwright for Python and Chromium in a test environment. Run `python tests/browser_smoke.py` from the root with the app installed in `.venv`. Set `CHROMIUM` to an installed Chromium executable or use `python -m playwright install chromium`. This test runs against a temporary database, a synthetic audio device and a deterministic speech adapter.

## Project notes

The team used ChatGPT for planning and Claude Code and Codex for implementation and testing. Runtime components include FastAPI, SQLite, faster-whisper, Silero VAD, AWS Strands Agents, llama.cpp and Qwen. See [workflows](WORKFLOWS.md), [decisions](DECISIONS.md) and [team responsibilities](TEAM.md) before contributing. Model weights, private clips and local databases stay outside Git.
