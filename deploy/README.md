# Miraaz household deployment

Run on a single computer for one household. Open <http://127.0.0.1:8765/> on that computer. Keep the cookbook and model server on loopback. There is no multi-user login or public sharing service.

## Deploy on AWS

The [DevOps runbook](aws/README.md) covers a private EC2 pilot with encrypted storage and a separate public CloudFront sample demo. Use the cloud release package for the pilot so the browser shows where the cookbook is stored.

## Check a prepared laptop offline

In the project root, run the command for your system. Add `--mode voice` to check Whisper without Qwen, or `--mode text` to skip all model checks.

| System | Read-only check |
|---|---|
| Windows PowerShell | `py -3.13 deploy/install.py --check-assets` |
| Linux | `python3.13 deploy/install.py --check-assets` |

This check uses the Python standard library. It reads the project Python executable, installed package metadata for direct pins, and files required by the selected mode. It does not create a virtual environment, install packages, download files, start services or open a cookbook. A fresh ZIP will report missing prerequisites until setup is complete.

- **OK** means the stated check passed. The default weights must match their SHA-256 pins. Whisper metadata uses file sizes. The check only inspects executable presence and permissions for Python and llama-server. If you use `--whisper-dir`, the report marks those custom files as unverified.
- **MISSING** or **INVALID** means the corresponding file or package needs attention. Restore it from a trusted copy or complete setup below. The check returns exit code 1 for these failures, 0 on success and 2 for invalid arguments.
- To test actual inference on an installed machine, run `.\.venv\Scripts\python.exe -m scripts.launch --check` on Windows or `.venv/bin/python -m scripts.launch --check` on Linux. Use the same mode and overrides. This starts the selected models and uses temporary recipe data.

## Install and start

Use Python 3.13 on x64 Linux or Windows. On Linux install the distribution’s Python venv support or have uv on PATH. Extract the ZIP into a writable folder, enter the Miraaz directory and run one command.

```bash
python3.13 deploy/install.py
```

On Windows use `py -3.13 deploy/install.py`. The installer uses uv if available, otherwise Python venv and pip. It installs the application requirements with the tested Linux dependency constraints. Platform-specific packages may differ on Windows. The default full mode downloads about 3.25 GB from GitHub and Hugging Face, including the CPU runtime, Whisper small and Qwen3.5-4B Q4_K_M. The model weights and executable archives have pinned SHA-256 digests. No AWS credentials are needed.

| Mode | First start on Linux | Services |
|---|---|---|
| Full | `python3.13 deploy/install.py` | Whisper, local llama.cpp on 8787, AWS Strands and the rules guard |
| Voice | `python3.13 deploy/install.py --mode voice` | Whisper and rules, including recording imports |
| Text | `python3.13 deploy/install.py --mode text` | Typed capture, replay and rules without model downloads |

All modes support written recipes, review, local covers, cooking mode and multilingual PDF downloads. Appending `--check` to the installer still installs dependencies and prepares models. It exits after the startup trial without serving the app. Startup checks use temporary recipe data and leave an empty ownership file in the data directory. Use Ctrl+C to stop. After installation, use `.venv/bin/python -m scripts.launch` or on Windows `.venv\Scripts\python.exe -m scripts.launch` with the same mode and paths to run offline.

- Use `--data DIRECTORY` for a persistent private directory outside the application. The default is `data` under the application root. Always supply the same directory when upgrading.
- `--port` changes the app port. `--model-port` changes the separate local model port. Use a free port. The full launcher starts and stops its own model process.
- If the model host is unavailable, prepare files on an approved connected machine with `python scripts/fetch_models.py whisper qwen`. Copy the complete `models` tree. For an offline install also prepare Python dependencies and copy the matching platform's verified runtime archive under `tools/downloads`. The installer rechecks existing downloads. A mismatched file stops startup.
- For an existing compatible Whisper small conversion, supply `--whisper-dir DIRECTORY`. This explicit override skips the pinned Whisper digest check. For a compatible native llama.cpp build use `--llama-server FILE`. The CPU runtime used here is build 13368.
- A full startup requires an accepted agent correction to the offered ghee entry, unchanged carrots, the cue before milk, successful journal replay, reopen, three PDF exports and deletion. Failed checks stop startup. Voice and text modes use rules and are selected explicitly. Startup uses fixture text and a synthetic decoder warm-up. It cannot verify real speech accuracy.
- `GET /readyz` returns 204 when the database responds and any enabled model server answers. A failure returns 503. This endpoint provides no recipe data or browser cookie. The detailed `/api/health` route requires the browser cookie.

## Optional Linux user service

Place the release at `~/.local/opt/miraaz`. From that folder run the following commands as the desktop user. This service uses full mode and stores the cookbook separately in `~/.local/share/miraaz`. To use an existing cookbook, set the service's `--data` to that directory before starting.

```bash
python3.13 deploy/install.py --check --data "$HOME/.local/share/miraaz"
mkdir -p "$HOME/.config/systemd/user"
cp deploy/miraaz.service "$HOME/.config/systemd/user/"
systemctl --user daemon-reload
systemctl --user enable --now miraaz.service
curl -i http://127.0.0.1:8765/readyz
```

Allow time for model warm-up. Inspect startup with `journalctl --user -u miraaz.service`. Stop with `systemctl --user stop miraaz.service`. Avoid a second instance or a development reloader against the same data directory.

## Verify the deployment

1. Select the sample replay and finish after the last cue. Confirm 2½ chamach ghee, no milk amount, and the cue before the milk step. Save and reopen. Download a PDF. In full mode inspect the actual agent decision and validator in the evidence drawer.
2. Try a consented microphone session with pause and resume. Check device release, corrections and visible latency. For an isolated recording check, run `.venv/bin/python -m scripts.check_recording PATH --language hi`. Use `--agent-port 8787` to exercise a running full service and `--clips` only with permission for temporary playback. Use `--model DIRECTORY` for a custom Whisper folder. The check exercises restart, PDF and deletion. Compare the actual content separately.
3. Try a written copy, reorder steps, save, search the book and open the original. Verify the original quotes and retained clips are still available. Delete test recipes.

## Privacy and upgrades

Audio retention is opt-in. Text, decisions, photos and consented clips remain unencrypted in the local directory. Protect it with the operating system's account and disk controls. Do not publish it. The app cannot revoke exported files or external backups. Written copies are separate recipes and must be deleted separately.

For an upgrade stop Miraaz first, back up the entire private directory together, then install the new release in a fresh folder. Verify against a private copy before switching to the live directory. To roll back, stop the new version and restore the previous application and its matching data backup together. The app refuses newer database versions. Keep backups only with consent.
