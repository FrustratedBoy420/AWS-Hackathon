# Import and check a voice recording

## Run the app

Install the requirements from [README](../README.md) using Python 3.13. The project downloader verifies the pinned Whisper weights. A machine that already has the model can run offline. From the repository root with the virtual environment active, run these commands in Bash.

```bash
python scripts/fetch_models.py whisper
MIRAAZ_ASR=1 MIRAAZ_PORT=8765 python -m server.app
```

On Windows use PowerShell.

```powershell
python scripts/fetch_models.py whisper
$env:MIRAAZ_ASR = "1"
$env:MIRAAZ_PORT = "8765"
python -m server.app
```

Open <http://127.0.0.1:8765/> on the same machine. If another team member already downloaded the model, copy the verified `models/faster-whisper-small` directory into the same location. Alternatively set `MIRAAZ_WHISPER_DIR` to an existing compatible CTranslate2 Whisper small folder containing its tokenizer, vocabulary and configuration. The default rules pipeline works without the separate Qwen download. See [agent setup](../README.md#use-local-audio-and-the-recipe-agent) to enable Strands.

## Check the result

1. Choose **Import a recording** beside **Your recipes**. If the shortcut is missing, check that the footer shows Whisper. A disabled option under **Record a recipe** means speech is unavailable.
2. Choose a permissioned recording with a single audio stream and no video. Use WAV, MP3, M4A, AAC, Ogg, Opus, FLAC or WebM. Stereo is fine. The maximum is 64 MiB and 30 minutes of decoded audio. There is no URL downloader.
3. Enter a name if the speaker does not name the dish. Select Hindi/Hinglish, English or automatic language detection. The screen language is independent. Select voice retention only with permission. Start the import.
4. Progress counts speech intervals. The app can finish a segment before stopping. Refreshing during recognition reconnects to the active import. If the upload itself is interrupted, check the recipe book before retrying.
5. Check **Full transcript**, step sources, the correction history, quantities, unknowns and warnings. Timestamps refer to the decoded recording. Several sentences from the same interval share the original clip. Splits and voice boundaries are estimates. Review every amount, especially with music, overlapping speakers or a language change.
6. Expand **Phrases to check** to see what Miraaz left out and why. Choose **Edit in a copy** next to a phrase to select it in the editor. If the same words appear twice in the line, Miraaz selects the whole line. You can also open **Correct a copy** to fix several phrases or separate commands into lines. The result is a new draft made from your text. Its history starts separately and has no voice links. The original remains unchanged. Delete both if you want both removed.
7. Save, restart the app, reload the browser and reopen. Listen to clips where retained. Confirm **Delete** when finished. The source file on your device and any backups remain outside the app.

The importer decodes the upload in memory, downmixes to 16 kHz PCM and uses Silero to locate speech. It sends recognized phrases through the same guarded recipe pipeline as live speech with replay provenance. It never injects a spoken reply to a question. Only the local app stores the transcript, decisions and optional clips. On a hosted preview those files live on the preview computer. No third-party speech service is contacted.

Unclear evidence, a missing method, recognition failures and interrupted work can require an incomplete save. The vocabulary and rules cover a subset of cooking language. The importer does not guarantee speaker identification, transcription accuracy, arbitrary dish support or ingredient accounting across branches. Verify the recipe before cooking from it.

## During a capture

Select the spoken language independently for a microphone, WAV replay or imported recording. A dish name is optional. The sample replay has its own title. A recording with no recognized steps requires review and an incomplete save. After an unexpected disconnect use **Recipe book** to reload and find the interrupted draft. The microphone stays off until the next explicit start.

## Isolated test

With the development dependencies installed, run this from the repository root on a recording you can process.

```bash
python -m scripts.check_recording path/to/recording.m4a --language hi
```

Use `--language en` or `--language auto` when appropriate. Add `--clips` only with permission to write temporary clips. Add `--agent-port 8787` to use an already running Qwen service with Strands. Use `--model DIRECTORY` for a separate compatible Whisper small model.

The test uses a temporary database, uploads through the protected API, saves, closes and reopens the store, checks evidence and retained clips, exports all three PDF languages, then deletes the test recipe. It prints counts and timing without the speech. A nonzero exit indicates a failure, an incomplete draft, or no agent revision when an agent was requested. An exit of zero confirms the checks ran. Check the content separately against the original audio.
