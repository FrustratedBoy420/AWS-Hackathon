# For Mridul: decisions and approvals from Sachi's QA work

Sachi, 20 Dec 2026, final version 12:30 IST. **Nothing here has been answered or approved by Mridul.**

Items that the owner's own words or the merged code already settle were finalized from that evidence; they are listed in § 3 so they can be overridden. What remains is either a real product choice or something only Mridul can authorize. Answers go in `DECISIONS.md` as usual.

## 1. Product decisions (each has a recommendation; none blocks T14)

| # | Question | What happens now | Recommendation and reason |
|---|---|---|---|
| D1 | Smoke 04 ("Do chamach ghee daala, nahi dhai chamach."). The owner wrote "preserve original phrase". Is keeping the full sentence as the step's evidence enough, or must the step also show that "do" was said first? | One ghee step at 2½; the full sentence (voice and words) is the step's evidence; no correction entry | **Keep as is.** The cook repaired the amount inside one sentence, so nothing was ever recorded as 2. A history entry "2 → 2½" would describe a write that never happened. The original words stay available as evidence. T14 scores the current behaviour as a pass |
| D2 | Smoke 11 ("Kal ghee daalenge."). Should the recipe show a **planned** ghee step, or nothing? | A planned ghee step | **Keep planned.** Contract D-025 defines `phase: planned` for exactly this; the owner wrote "no completed addition", not "no addition"; the step becomes completed later if the cook says it was added. T14 passes either way |
| D3 | One Hindi vocabulary for the mock and the real app? | Mock: सेव करें, डिलीट करें, मात्रा बताई नहीं, निशानी. App: सहेजें, हटाएँ, नहीं बताया, संकेत | **Use the app's terms**, because the app is what users see. Then Sachi updates about 25 strings in `web/mock/` and reruns the language test. Small and reversible |

## 2. Approvals only Mridul can give

| # | What | Detail |
|---|---|---|
| A1 | Fix P1: questions never record a step | 21 lines in `server/rules.py` and 44 tests; patch ready (`docs/qa/proposed-fixes.md`). On `main`, "Did I add the ghee", "Doodh kab daalna hai" and "दूध डाल दूँ" add steps when the rules decide alone. OK for Claude or Codex to apply in a PR? |
| A2 | Doc fix P2 | Replace the non-existent `test_dedupe.py` in `PLAN.md`, `TEAM.md` and `WORKFLOWS.md` |
| A3 | Doc fix P3 | `WORKFLOWS.md` § 3: the 12 clips are the Hinglish `cases.json` lines (see § 3 below) |
| A4 | Run T14 on the demo laptop | Pass A (text) can run now on current `main`. Pass B needs T12 |
| A5 | T15 go-ahead | Script and data plan (`docs/qa/usability-script.md`); who takes part (Q-3); your sample recipe with voice clips for Part 2 |
| A6 | T11 review | Checklist in `docs/sachi/t11-review-checklist.md` |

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
