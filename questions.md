# Miraaz setup and release questions

Replace each **Answer** line with a short reply and commit this file. This repository is public. Keep recordings, transcripts, credentials, private links and account details out of your replies.

## Model setup

### 1. Can the environment owner enable the model downloads?

The cloud voice check passed with a separate Whisper build. The pinned Whisper and Qwen downloads are still blocked. Can you keep package managers enabled, allow the following hosts under **Edit Environment → Network**, and select **Apply to this chat**?

- `huggingface.co`
- `cas-bridge.xethub.hf.co`
- `cdn-lfs.huggingface.co`
- `cdn-lfs-us-1.hf.co`

**Answer** — Applied / unable to change / pending

### 2. Has the full build passed on the demo laptop?

The [installer in PR #15](https://github.com/FrustratedBoy420/AWS-Hackathon/pull/15) checks Whisper, Qwen through Strands, a recipe correction, reopening and PDF export. If you tried `py -3.13 deploy/install.py --check` on Windows, which checks passed? If one failed, share the failing step and a redacted error. If you tested only the individual models, say which ones worked.

**Answer** — Pending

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
