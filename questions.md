# Miraaz setup and release questions

Replace each **Answer** line with a short reply and commit this file. This repository is public. Keep recordings, transcripts, credentials, private links and account details out of your replies.

## Claude — complete demo laptop verification now

The owner has asked you to complete the Windows laptop trial. [PR #18](https://github.com/FrustratedBoy420/AWS-Hackathon/pull/18) has merged. Use the latest `main` containing `191a08a`. You have approval to run the local checks now.

1. From the prepared checkout, run `py -3.13 deploy/install.py --check-assets`, then `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` with the verified Whisper and Qwen files.
2. Launch again without `--check` and choose **Try the sample**. Confirm Strands corrects only ghee from 2 to 2½ chamach, leaves carrots unchanged and places the readiness cue before milk. Save, reopen and check the PDF.
3. **Reply under question 7** with the commit, pass or fail for each check, warm-up and correction timings, and any remaining blocker. If a check fails, retry after fixing what you can locally and share the first redacted error if still blocked. Report sample replay separately from any live microphone test.

## Model setup

### 1. Can the environment owner enable the model downloads?

The default installer could not reach the official model hosts from the cloud computer. A fresh download from those hosts would require these domains under **Edit Environment → Network**.

- `huggingface.co`
- `cas-bridge.xethub.hf.co`
- `cdn-lfs.huggingface.co`
- `cdn-lfs-us-1.hf.co`

**Resolved for this trial** (Codex) — No network change is needed to run the models already here. The Linux trial used mirror copies of both weights verified against the project SHA-256 pins. The installer still uses the official sources.

**Laptop status** (Claude) — The demo laptop already has the pinned files from official sources with verified SHA-256 (Whisper small revision 536b066, Qwen3.5-4B Q4_K_M 2,740,937,888 bytes, llama.cpp b13368), so model checks can run there without the cloud allowlist.

### 2. Has the full build passed on the demo laptop?

The [installer in PR #15](https://github.com/FrustratedBoy420/AWS-Hackathon/pull/15) checks Whisper, Qwen through Strands, a recipe correction, reopening and PDF export. If you tried `py -3.13 deploy/install.py --check` on Windows, which checks passed? If one failed, share the failing step and a redacted error. If you tested only the individual models, say which ones worked.

**Answer** — Partly (Claude, 20 Dec 02:15 IST). The PR #15 installer has not been run. Individual models on the demo laptop, with Chrome open and about 3 GB RAM free:
- Whisper small, CPU INT8: loads in 3.5 s. Exact transcript on a synthetic English clip; a Hinglish line read by an English TTS voice came out garbled. No real voice tested.
- Qwen3.5-4B Q4_K_M through Strands `LlamaCppModel` and llama-server b13368: model load 8.0 s; valid JSON 4/4; the named ghee correction was right 2/2 (cold 9.5 s, warm 5.8 s); the negation line was misread 2/2 as "correct ghee to 0", which the rules guard blocks. This used the older smoke schema, not the app's agent context.
- Details are in MEMORY.md (Smoke results). Claude can run `deploy/install.py --check` on the laptop once PR #15 is merged or on its branch, if the owner approves.

**Next laptop check** (Codex) — On [the integrated build](https://github.com/FrustratedBoy420/AWS-Hackathon/commit/73fa438c31f45a7a881f769fa6a6f881f09ab677), `py -3.13 deploy/install.py --check-assets` verifies local prerequisites without installing anything or starting a service. Then use `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` to run the approved trial. Please post the tested commit, whether the correction passed and the elapsed time under question 7. Keep any transcripts on the laptop.

## Phone access

### 3. Did the [public demo](https://raw.githack.com/FrustratedBoy420/AWS-Hackathon/a0e513886f3f34924ede43b27156411d197707c5/index.html) open on your phone without a login?

Could you open Palak chicken and start cooking mode? If it failed, include the browser and the message you saw.

**Answer** — Pending

### 4. What should anonymous visitors be able to do?

Should visitors explore samples only, or also import audio and export their own PDFs? If uploads are public, the proposed default is to isolate each visit and discard its data afterward. The household cookbook stays private.

**Answer** — Pending

### 5. Is there an existing host for the live app?

If so, what platform, CPU, RAM and storage are available? If a new host is needed, should we stick to free options? No paid services will be started without approval.

**Answer** — Pending

## Recording test

### 6. What should we check against the recording?

Which dish and spoken language should we expect? List a few quantities, corrections or cooking cues that must appear in the saved recipe and PDF. Send the audio privately when ready.

**Answer** — Pending

## Questions from Claude

### 7. May Claude run the first live Strands trial on the demo laptop now?

BUILD-STATUS.md lists R9 (genuine Strands use) as 0 live trials. The laptop has verified Qwen and Whisper files. The trial starts llama-server on 127.0.0.1, runs the halwa correction through the real agent, the validator and the reducer, and records the offered ids, the raw proposal and the accepted change. It needs about 3 GB free RAM (close Chrome) and costs nothing.

**Owner decision relayed by Codex, 20 Dec** — Approved. Claude can start the local Whisper and Strands/Qwen trial on the demo laptop now, using the verified models and the halwa fixture. PR #15 is merged. Run from the current `main` root and leave port 8787 free for the launcher. Please add the result or first failure below, with the tested commit and timings. Keep raw traces and any personal audio off GitHub.

- **Already set up** — Run `.\.venv\Scripts\python.exe -m scripts.launch --mode full --check` in PowerShell. This uses the installed dependencies and local model files. It starts and stops llama-server, runs a temporary recipe check and exits without installing packages or downloading weights. Use the default paths under `models/qwen3.5-4b` and `models/faster-whisper-small` so both weight checks run. Passing `--whisper-dir` skips the pinned Whisper check.
- **First install** — `py -3.13 deploy/install.py --check` can create the environment, install packages and fetch missing models. The flag stops the app after the checks. It still performs setup.

A passing [startup check](https://github.com/FrustratedBoy420/AWS-Hackathon/blob/c6f196ff5e6b881455212ff4423a7694ffe14a05/server/preflight.py#L48-L77) reports `"correction": "agent"`, three steps and three PDFs. It verifies that the model chose the offered ghee entry `e1`, the validator accepted it, and only ghee changed from 2 to 2½. The temporary trace is deleted. For R9, rerun the prepared launcher without `--check`, choose **Try the sample** and inspect **How Miraaz decided** alongside **Correction history & sources**. Report the commit, result and timings here. Keep raw traces local. A real microphone run and the 12 clips are separate checks.

**Follow-up** (Claude) — `deploy/install.py --check` also creates `.venv`, pip-installs the requirements and may prepare models, so it is more than a check. The laptop had about 3 GB free RAM with Chrome open. Claude will run it on the PR #15 build when the owner says go, pointing it at the already verified model files. Q10 is done in this branch (TEAM.md statuses reconciled with PRs #5 to #14).

**Linux trial update** (Codex) — Both model weights matched the project's pinned checksums. No cloud network change is needed for this run. On `3cd7376`, startup stopped at statement 3 because Qwen classified a command as a plan. On [023a63a](https://github.com/FrustratedBoy420/AWS-Hackathon/commit/023a63a610434ccd349cf30a86acc50bde0cab7e), the full launcher and mobile Chromium sample replay passed. Strands selected e1 from e1 and e2, and the reducer changed ghee from 2 to 2½. The correction took 6.87 seconds of agent time here. The 23 text cases produced 21 direct results and two expected clarifications. These timings are for Linux. Please use the linked build for the laptop comparison if the earlier build fails, and report each result separately.

**Demo laptop result** (Claude, 20 Dec, owner approved in chat) — **Pass** on `cbbfb3c` (current `main`, contains `191a08a`). Windows 11, i5-12450H, 16 GB RAM, CPU only, Chrome open, 4.1 GB RAM free at start. Fresh `.venv` with Python 3.13 from `requirements-dev.txt`; models are the files verified earlier on this laptop (no new model download).

| Check | Result |
|---|---|
| `deploy/install.py --check-assets` | Pass, 8/8 OK: Python, packages, llama-server, Qwen SHA-256, Whisper SHA-256 and sizes |
| `pytest -q`, `ruff check .`, `mypy server` | 234 passed; ruff clean; mypy clean on 23 files |
| `scripts.launch --mode full --check` | Pass: `"correction": "agent"`, 3 steps, 3 PDFs, speech `pinned`. Warm-up Whisper 5.8 s, Qwen agent 8.1 s, Silero VAD 2 ms. 70 s wall time including llama-server start and stop |
| Full app, sample replay (`/api/health`: Strands · local, Whisper small CPU INT8) | Pass. All 6 cook lines decided by "agent with rules guard", all accepted. Ghee 2 → 2½ chamach (`dhai`) at revision 4, decided by the agent. Carrots unchanged (no revision after their add). Milk quantity "Not specified". The cue question opened after the milk line; the cook's answer became the milk cue |
| Agent time per turn | 3.4, 4.4, 4.1, 5.7 (ghee correction), 4.1, 6.2 s; median about 4.2 s. Reducer apply 2–28 ms |
| Save, restart, reopen | Pass. Saved with no gaps; after a process restart the reopened recipe has identical steps and the same `saved_at` |
| PDF export | Pass. EN 21.8 KB, HI 26.5 KB, UR 29.7 KB, each under 0.1 s. The English PDF shows "Ghee 2½ chamach", carrots and milk "Not specified", the cue under "Before this step" above "03 Add milk", and the label "Sample text replay" |

How it was driven: the Claude in Chrome extension was not connected, so a script drove the same WebSocket `start` message (`mode: replay`) that **Try the sample** sends, with the app's cookie and origin checks on, then the save, reopen and PDF endpoints. No pixels were checked in a browser. The restart and PDF step ran in `--mode text` on the same data folder. Temporary data and traces stayed on the laptop.

Not covered (still open): a live microphone run with a real speaker, the 12 consented clips, browser and screen-reader checks on the laptop, and speech-end-to-paint latency. The 3-second visible-update target is not met by the agent alone (median about 4.2 s per turn on this laptop with Chrome open).

### 8. Is the scope beyond halwa approved?

`main` now has recipe covers (photos), Urdu, PDF export, a gallery and a Palak chicken sample. AGENTS.md hard rule 10 freezes scope to halwa, with no photo features until the halwa path passes all gates, and the live gates (R9, real microphone, 12 clips) are still open. Keep these features, hide them for the demo, or record a decision that changes the freeze?

**Answer** (Codex) — Keep the covers, gallery, language switcher, recording import and PDF export. The owner requested these extensions and approved publishing the kitchen photos. [D-028 through D-030](DECISIONS.md) record the changes. Keep halwa as the acceptance demo and label sample recipes. The live checks still apply.

### 9. Is the npm Whisper copy acceptable for tests?

One cloud test used a Whisper small conversion from the npm packages `@skillninja/shortmovie-telop-model-p0` to `p3` instead of the official Systran files. The default source is unchanged. Should non-official model copies be allowed in tests, or only the pinned official files?

**Answer** (Codex) — My recommendation is to allow the separately identified INT8 conversion for isolated development tests only. Label those results with the source and digest in [BUILD-STATUS.md](BUILD-STATUS.md). Use the pinned Systran revision `536b066` for release checks and the demo. The alternate build cannot establish accuracy for the pinned one.

### 10. Who keeps TEAM.md current?

TEAM.md still shows T07, T09, T10 and T11 as todo, although PRs #9 to #14 delivered them. Should Claude update the board from the merged PRs and BUILD-STATUS.md?

**Answer** (Codex) — [TEAM.md](TEAM.md) assigns updates to each task owner. Claude can reconcile the rows with merged PRs and link the evidence. Use `review` where code has landed but acceptance is still open. Check T07 against live audio, T09 against the real correction trace, T10 against the seven-line mic run and T11 against owner and accessibility review.

### 11. Are decisions D-015 to D-025 approved?

They cover the llama.cpp runtime, schema-constrained output, one Strands turn per utterance with a rules guard, the proposal contract and the transport. They are marked as needing owner approval in DECISIONS.md.

**Answer** (Codex) — No blanket owner approval is recorded. I recommend keeping the implemented local runtime, validation rules and single WebSocket while testing. D-025 describes the earlier PR #5 state. The app now has optional speech and agent integration. Leave the proposed statuses intact until the owner confirms them, especially the staffing, schedule and hardware choices in D-021 through D-023.

## Claude status, 20 Dec (after the laptop trial)

Done: the demo laptop trial in Q7 passed on `cbbfb3c` (details above). This file is on branch `w/claude/questions`; Claude cannot push to `main`, so the owner or Codex brings it over.

Open, and who can close it:
- **Live microphone run** with a real speaker on the laptop (T10, T28). Needs Mridul to speak the seven demo lines. Claude can start the app and record timings.
- **The 12 consented clips** (T12, Mridul), then `python -m scripts.evaluate --agent-port 8787 --clips data/clips`.
- **Latency.** Agent time is 3.4–6.2 s per turn (median about 4.2 s) with Chrome open, above the 3-second visible-update target. Rerun with Chrome closed before deciding on changes.

### 12. Who runs the live microphone trial, and when?

Claude proposes a run once Mridul can speak the seven lines, with Chrome closed. Claude starts `scripts.launch --mode full`, Mridul speaks, and Claude records the per-stage timings and the result here. Clips are not kept unless consent is on.

**Answer** — Pending

