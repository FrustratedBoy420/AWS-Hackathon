# T18 preparation: claims inventory from the current README

Sachi, 20 Dec 2026. **This is preparation, not the T18 check.** The check starts when Claude's T18 draft PR exists (README plus submission text), after T16, with T14 numbers and, once T17 reopens, the video.

**How it was built.** Each factual sentence was taken from `README.md` on `main` `062376f`. When the draft arrives:
1. diff it against this list (`git diff 062376f -- README.md`);
2. add new claims and drop removed ones;
3. copy the rows into `docs/qa/release-check.md` § 1 and give each a verdict there.

"Known now" records only what was read in the code or `MEMORY.md` today. It is not a verdict.

| # | README line | Claim | Evidence to check at T18 | Known now (read-only, 20 Dec) |
|---|---|---|---|---|
| C1 | 3 | Works while a cook explains gajar ka halwa in Hindi, English or Hinglish | T14 pass A and B by language; `MEMORY.md` | Text: Hindi, Hinglish and English probes pass in rules mode (English 9/12). Audio: **no real clips yet** (T12) |
| C2 | 3 | A late correction changes ghee 2 → 2½ with carrots untouched | `test_halwa.py`; T14 smoke 01–03; T28 live run | Text and fixture tests pass. Live mic run **not done** (T10, T28) |
| C3 | 3 | After a pause, asks how the cook knew it was time to add milk | Control 1; T28 | Text passes; live **not done** |
| C4 | 3 | The amount stays unspecified unless spoken | Hard rule 3; fixtures | Text passes ("Not specified" / "नहीं बताया") |
| C5 | 5 | Typed input and sample text replay work without model downloads | Clean-clone run, `--mode text` (T30) | Not yet checked in a clean clone |
| C6 | 5 | The agent uses the open-source AWS Strands SDK with local llama.cpp; no AWS credentials or paid inference | T25 rules quote; launcher `"correction": "agent"` | Launcher passed on the demo laptop on `cbbfb3c` (`questions.md` Q7); T25 quote **todo** |
| C7 | 9 | AWS runbook: private EC2 pilot with encrypted storage; public CloudFront sample demo | `deploy/aws/README.md`; whether it was deployed | Files exist; deployment status not checked |
| C8 | 13 | `deploy/install.py` sets up, downloads and verifies models, launches llama.cpp, warms services, checks the correction, cue, restart and exports | Run on a clean machine (T30) | `--check-assets` 8/8 on the demo laptop (Q7) |
| C9 | 13 | Open `http://127.0.0.1:8765/` | `scripts/launch.py` default port | Launcher default port 8765; loopback bind |
| C10 | 42 | Sample replay: last line after about 37 s | `fixtures/halwa.json` timing | Fixture's last line is at `t_ms` 37000 |
| C11 | 42 | Readiness question after three quiet seconds | Cue timer setting; T27 | `server/cuepolicy.py` default `quiet_ms` 3000; live timing not measured (T27) |
| C12 | 42 | Save, restart and reopen keeps the recipe | Q7 save/restart/reopen pass; T30 | Passed on the demo laptop (Q7) |
| C13 | 50 | Header offers English, **हिन्दी**, اردو | `web/index.html`, `web/locale.js` | **Spelling differs inside the app:** header `web/index.html` uses हिन्दी, `web/locale.js` uses हिंदी (the mock also uses हिंदी). Raise with Claude or Codex; teammate-owned |
| C14 | 53 | Photos: 7 included; JPEG, PNG or WebP up to 8 MiB and 24 megapixels | `server/covers.py`; `MEMORY.md` | `MAX_BYTES` 8 MiB and `MAX_PIXELS` 24,000,000 in `server/covers.py`; owner approved 7 photos (`MEMORY.md`) |
| C15 | 55 | PDF in the interface language; cues in the cook's words | Q7 PDF check; T30 | EN, HI, UR PDFs passed on the demo laptop (Q7) |
| C16 | 60–61 | Pinned models: faster-whisper small, Qwen3.5-4B Q4_K_M, llama.cpp b13368 | `scripts/fetch_models.py` digests; `MEMORY.md` | Same versions verified on the demo laptop (Q1, Q7) |
| C17 | 74 | Strands proposes, code checks and compares with a rules pass; only the reducer changes steps | `server/pipeline.py`; `decided_by` in traces | Matches the code read in Phase 2 (`_conflict`, `missing_guard`) |
| C18 | 78 | Voice retention off by default; local data unencrypted until deletion; Delete removes recipe, history and audio | App and consent copy | Not rechecked today |
| C19 | 79 | Both services on loopback | `scripts/launch.py` | `127.0.0.1` for llama-server and Uvicorn |
| C20 | 80 | Text and synthetic tests do not prove accuracy or latency; full path still needs testing on the intended laptop | `MEMORY.md` | Accurate today. After T14, update with real numbers |
| C21 | 91 | `scripts.evaluate`: 12 smoke, 5 controls, 6 pitfalls; prints no speech; nonzero exit on a miss | `scripts/evaluate.py` | Confirmed: 23 cases; prints labels, outcomes, timings only |
| C22 | 97 | AI tools: ChatGPT for planning; Claude Code and Codex for implementation and testing | `PLAN.md` T18 row; release check § 2 | Check that the named Claude models match what was used |
| C23 | 97 | Weights, private clips and local databases stay outside Git | `python docs/qa/repo_scan.py` | Scan on 20 Dec: nothing flagged in tracked files or history |

## Facts the draft will need (numbers only from the demo laptop)

| Fact | Source | Status |
|---|---|---|
| Smoke results with denominators | T14 (`docs/qa/t14-results-draft.md`) | Not run |
| Live seven-line run | T10, T28 | Not run |
| Latency (speech end to visible update) | T27 | Not measured. Agent alone was 3.4–6.2 s per turn with Chrome open (Q7) |
| Usability findings | T15 (`docs/qa/usability-notes.md`) | Not run |
| AWS rules quote | T25 | Todo |
| Video timestamps | T17 | On hold |

## Commands for the T18 day

```
git fetch origin && git switch --detach <draft PR head>      (in a separate clean clone, not this checkout)
git diff 062376f -- README.md                                 (what changed since this inventory)
python docs/qa/repo_scan.py --range origin/main...HEAD        (privacy checks P1–P3 for the PR)
python docs/qa/repo_scan.py                                   (whole history, for T19)
```

The clean-clone run that follows the README word for word is T30 (Claude). Sachi's T18 check compares claims with evidence and does not edit the README.
