# For Mridul: decisions and approvals from Sachi's QA work

Sachi, 20 Dec 2026. Written 12:30 IST; updated 14:00 IST. **Mridul approved the items in §§ 1–2** (relayed by Sachi on 20 Dec). D1 and D2 were read as approved as recommended, since they were in the approved checklist; neither needs a change, and **Sachi should confirm** this with Mridul. Answers can go in `DECISIONS.md` as usual.

## 1. Product decisions

| # | Question | Decision | Result |
|---|---|---|---|
| D1 | Smoke 04: is the full sentence as the step's evidence enough for "preserve original phrase"? | **Approved: keep as is** | No change. T14 scores the current behaviour |
| D2 | Smoke 11 ("Kal ghee daalenge."): planned step, or nothing? | **Approved: keep planned** (D-025 `phase: planned`) | No change |
| D3 | One Hindi vocabulary for the mock and the app? | **Approved: use the app's terms** | Applied: 40 strings in `web/mock/`; `docs/design/copy-hi-devanagari.md` § 10 |

## 2. Approvals

| # | What | Status |
|---|---|---|
| A1 | P1 question fix and 44 tests | **Approved; applied** on `sachi/my-tasks`, uncommitted (`docs/qa/proposed-fixes.md`) |
| A2 | P2 `test_dedupe.py` wording | **Approved; applied** |
| A3 | P3 clip-language wording | **Approved; applied** |
| A4 | Run T14 on the demo laptop | **Approved.** Waits for the demo laptop and the P1 PR; pass B also waits for T12 |
| A5 | T15 go-ahead | **Approved.** Waits for T10's mic run, a participant's consent and Mridul's sample recipe |
| A6 | T11 review | **Approved.** No per-row comments received |

**Still open for Mridul (not decisions):**
- record the T12 clips;
- save the sample recipe;
- merge the PR once Sachi opens it.

## 3. Finalized from evidence (say if you disagree)

| Item | Final choice | Evidence |
|---|---|---|
| Smoke 06, 07 (clarify) | Pass = nothing written and a question asked. Wording recorded, not scored | Owner: "clarify target", "clarify dahi vs dhai"; wording is UI copy |
| Smoke 08 | New dahi (yogurt) instruction, ghee unchanged | Owner: "new yogurt instruction, ghee unchanged" |
| Smoke 09 | New ghee instruction 2½; first ghee unchanged | Owner: "new instruction, e1 unchanged" |
| Control C1 | One cue question about onion readiness, at a pause | Owner: "ask onion readiness"; demo: "ask after lull" |
| Two-ghee setup | Ghee 2 (completed), carrots, ghee 2 (completed) | The only setup where both entries fit "do nahi, dhai" equally; differing amounts are fixture `two_ghee_old_value_decides`; `scripts/evaluate.py` uses the same setup |
| Core cases | Smoke 01, 02, 03, 05, 12, control C3, demo lines 1–5 | Gate 4's path. 02 and 03 are the same correction spoken shorter or split by a pause, so including them is stricter |
| English clips | The 12 clips are the Hinglish `cases.json` lines; English is tested in text | T12: clips "from `references/contracts/cases.json`"; `evaluate.py` maps `01.wav`–`12.wav` to them |
| Audio testing | `python -m scripts.evaluate --clips`, after `docs/qa/prepare_clips.py` makes 16 kHz copies | Already in `WORKFLOWS.md` on `main`; sets starting states in a throwaway database; no live safeguard changed |
