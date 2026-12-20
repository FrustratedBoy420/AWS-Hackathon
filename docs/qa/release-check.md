# T18 release check (template)

Owner of this check: Sachi. **Claude drafts** the README and submission text (T18); **Sachi checks** them with this list. Then Claude does the final honesty review (T29) and the clean-checkout run (T30). Mridul does every publishing step (T19).

Prepared 20 Dec 2026 in Phase 2. **Empty template; nothing has been checked yet.** It is used once the T18 draft PR exists (it depends on T16 and T25).

**Ready for the check (Phase 3 prep):**
- `docs/qa/t18-claims-inventory.md`: 23 claims from the current README, each with the evidence to look for. Diff the draft against it and copy the rows into § 1.
- `docs/qa/repo_scan.py`: the privacy checks P1–P3. It prints paths and pattern names, never values.

Sachi **does not edit** the README directly. Each problem goes back as a comment on the draft PR, with the line and the evidence.

| Input | Where |
|---|---|
| README draft | Claude's T18 draft PR (branch `w/claude/...`) |
| Submission text draft | Same PR, or the team chat |
| Measured facts | `MEMORY.md` (numbers only from the demo laptop, D-023) |
| Decisions | `DECISIONS.md` |
| Smoke and usability results | T14 report and table in `MEMORY.md`; `docs/qa/usability-notes.md` |
| Rules quote for local Strands as AWS use | T25 quote in `MEMORY.md` |
| Video | T17 final cut. **T17 is on hold**, so the "matches the video" column stays empty until a cut exists |

## 1. Claims table

Add one row for every factual sentence in the README and submission text: numbers, features, "works offline", "uses Strands", languages, privacy.

| # | Claim (quote it) | Where (file and line) | Evidence (`MEMORY.md` line, test output, `DECISIONS.md` row) | Shown in the video? | Verdict |
|---|---|---|---|---|---|
| 1 | | | | — (T17 on hold) | keep / reword / remove |

**Verdicts:**
- **keep:** evidence found and it matches exactly.
- **reword:** evidence exists, but the sentence says more than it shows, for example "accurate" when the evidence is "11 of 12 in text".
- **remove:** no evidence, or not built.

## 2. Required sections

These come from the T18 row in `PLAN.md` and the release role.

| Section | Present | Matches evidence | Note |
|---|---|---|---|
| Problem (one paragraph) | | | |
| How it works (mic → ASR → agent proposal → rules guard → reducer → screen) | | | Must say the model proposes and code decides |
| AWS contribution: Strands Agents with a local model | | | **Only if it is true in the final take**, and matching the T25 rules quote |
| How to run (commands) | | | Must match the T30 clean-checkout output word for word |
| Runtime dependencies and model downloads | | | Versions match T32 pins and `MEMORY.md` |
| Measured results with denominators | | | Every number traced to `MEMORY.md`; text and audio results kept apart |
| Limitations (at least one honest one) | | | e.g. one speaker, one dish, CPU latency, recordings not encrypted |
| Credits and licences | | | Check each licence at its source; don't copy from memory |
| AI tools disclosure | | | `PLAN.md` T18: ChatGPT for planning; Claude Code with Opus, Sonnet and Haiku for coding. Confirm it is still complete |
| Privacy note | | | Recordings stay local under `data/`; nothing in git |

## 3. Honesty checks (AGENTS.md hard rules)

| # | Check | Pass |
|---|---|---|
| H1 | Replay is called replay. A replayed demo is labelled "Prerecorded audio replay" or "Sample lines replayed", never "live" (hard rule 6) | |
| H2 | Rules output is never described as agent output; `decided_by` is shown honestly (hard rule 6) | |
| H3 | No fixture or test result is presented as a live result | |
| H4 | Every number comes from a run on the demo laptop, with its denominator. No "up to", no rounding up | |
| H5 | No feature is claimed that is not built in the final version (check each one against the app, e.g. the trace panel, language switch, delete, encryption) | |
| H6 | No made-up facts in examples: no millilitres from "chamach", no milk amount (hard rule 3) | |
| H7 | Known failures from T14 (silent wrong updates, missed cases) are mentioned or fixed, not hidden | |
| H8 | The Hindi described in the README matches the build. Hindi UI copy is in Devanagari (Phase 1 decision); the cook's words stay as spoken | |
| H9 | Scope words match the freeze: one dish (gajar ka halwa), one speaker; no butter chicken, graph view, RAG, TTS or cloud storage claimed (hard rule 10) | |

## 4. Privacy and repository checks

Spot checks only. T30 and Mridul's T19 checklist are the full checks.

| # | Check | How | Pass |
|---|---|---|---|
| P1 | No recordings, WAVs or transcripts with personal details in the draft PR | `python docs/qa/repo_scan.py --range origin/main...<draft head>`; read `git diff --stat` | |
| P2 | No keys, tokens, account IDs or personal emails | Same scan; read the diff; `ruff check .` (S rules) | |
| P3 | No local paths (e.g. `C:\Users\...`) in the README | Same scan ("User home path"); search the diff | |
| P4 | Contributor names appear only as the team agreed | Compare with `TEAM.md` | |
| P5 | Links in the README open signed out (once the repo is public; Mridul, T19) | — | |

## 5. Result

```
Checked by: Sachi    Date and time (IST):    Draft PR and commit:
Claims checked: __    keep __ / reword __ / remove __
Sections missing: ______
Honesty checks failed: ______
Comments posted on the PR: yes / no (link)
Handed to Claude for T29: yes / no
```
