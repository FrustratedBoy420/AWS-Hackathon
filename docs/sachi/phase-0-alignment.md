# Phase 0 · Alignment (Sachi)

Plan: `docs/SACHI-IMPLEMENTATION-PLAN.md` § 4 Phase 0. Prepared 20 Dec 2026, 01:32–01:45 IST, on local branch `sachi/my-tasks` (not committed, not pushed).
Active scope: T11, T14, T15 and the T18 claims-and-evidence check. T17 is deferred (Sachi, 01:32 IST).

## 1. Requirement and dependency review

State checked on GitHub at 01:32 IST: `origin/main` is still at `d15efff`. There are no new commits and no open PRs. `web/`, `server/`, `tests/` and `baseline/` do not exist yet.

| Task | What Sachi must deliver | Depends on | Status of the dependency at 01:32 | Can Sachi start? |
|---|---|---|---|---|
| T11 Screens and copy (due 06:00) | Mock in `web/` reviewed by Mridul; 44 px targets, visible focus | T01 | T01 done | **Yes**, on the defaults below |
| T14 QA (due 12:00) | Gate report; 12-clip smoke table in `MEMORY.md`; zero silent wrong updates on the core path | T10 (10:00), T12 (05:00) | Neither started; T02–T04 that T10 needs are also todo | Prep only (Phase 2) |
| T15 Usability (due 12:00) | Notes on where an outsider hesitated | T10 | Not started | Prep only (Phase 2) |
| T18 Check (due 18:00) | Clean clone runs; every claim matches the evidence | T16, the README draft (Claude) | Not started | No; Phase 5 |

Observed risk: T06 (Mridul commits the baseline, due 01:30) is not on `main` yet. T02 depends on it, and T10 depends on T02. A slip there moves T14/T15.

## 2. What Phase 0 needs from Sachi

1. Send the message in § 3 to the team chat. Claude cannot post it.
2. Log each answer in § 4 as it arrives. Mridul records decisions in `DECISIONS.md`; Sachi does not write decisions on his behalf.
3. At 02:15 IST, any question still unanswered takes its default from § 4. Phase 1 can then start with your approval.

## 3. Message to send (edited after review)

Fill in the time when you send it.

```
Sachi · <01:37 AM> IST
Done: personal plan for T11, T14, T15 and the T18 check (docs/SACHI-IMPLEMENTATION-PLAN.md, local branch, not pushed). T17 video is on hold for now.
Doing: T11 screens and copy next.
Blocked: nothing yet. Unanswered questions take the default below at 02:15.
Numbers: none measured.

Questions for Mridul
Q1. Final demo script: the repo's 7 lines (MEMORY.md) or the 5 lines in your local handoff (contracts/cases.json)? Default: 7 lines. [F3]
Q2. Clip policy: save only the cue clip, or all clips? Default: the consent mock offers "Save voice clips: yes / text only", as in TEAM-FREEZE. [F6]
Q3. The 12 smoke clips (T12): please send the 12 sentences with the expected result for each. Default: I draft them from the smoke list in your local handoff for you to correct. [F4]
Q4. Which laptop runs the smoke test? The clips stay on yours and never go in git. Default: I run T14 on the demo laptop with you. [F5]
Q5. Latency: is any number pass/fail (3 s target vs p95 under 5 s)? Default: I report measured numbers only, no pass/fail. [F10]
Q6. OK that I review the T02/T03 fixtures and report gaps, but do not take them over? Default: yes. [F11]
Q7. Who does a second accessibility check on my screens? Default: the T15 outsider, plus you at the 06:00 review. [F12]
Q8. OK to put usability notes in docs/qa/usability-notes.md and the T14 table in its own MEMORY.md section? Default: yes. [F13]
Q9. OK that sachi/my-tasks is only for planning and each PR comes from w/sachi/<task>? Default: yes. [F1]
Q10. For the T18 claims check: is the AWS claim "Strands Agents with a local model", not Transcribe? Default: I check the README against whatever the final build shows. [F9]
Q11. Consent: if the T15 outsider speaks into the app, is their verbal OK enough, with no audio kept? Default: they use replay or text mode and do not speak. [F7]

For Claude (T04)
Can my T11 mock live in web/mock/, so T04 owns web/index.html and web/app.js? Which state names and element IDs will you use? Default: I propose them in docs/design/screens.md and you change them there.

For Varun
Which mic and ASR states must the UI show? I have: permission denied, device lost, catching up (backlog). Please send the exact ASR and model names and versions when known, for the T14 report.

FYI [F15]
The repo is already public and contains references/TEAM-FREEZE.html and docs/miraaz/*, which your local handoff calls private. Your call, Mridul; I will not change it.
```

## 4. Answer log

| Q | Flag | Answer | From | Time | Default used? |
|---|---|---|---|---|---|
| Q1 | F3 | | | | |
| Q2 | F6 | | | | |
| Q3 | F4 | | | | |
| Q4 | F5 | | | | |
| Q5 | F10 | | | | |
| Q6 | F11 | | | | |
| Q7 | F12 | | | | |
| Q8 | F13 | | | | |
| Q9 | F1 | | | | |
| Q10 | F9 | | | | |
| Q11 | F7 | | | | |
| Claude | F2 | | | | |
| Varun | — | | | | |
| FYI | F15 | | | | |

Flags left out on purpose: F8 (storyboard) is T17 only, which is deferred. F14 (video files and `.gitignore`) is T17 only. F16–F19 are facts, not questions: the missing `references/TEAM-FREEZE.md`, the handoff docs not in the repo, the `py` launcher, and the skills not being confirmed on this laptop.

## 5. Review of this phase

**Model use:**
- Claude Haiku drafted the message from the plan's flag table, per the plan's allocation.
- The main session (Claude Opus) reviewed it, because a wrong default here would mislead the team.

**Changes made to the Haiku draft after review:**

| Problem in the draft | Fix |
|---|---|
| Said T11, T14 and T15 were "blocked" on all 11 questions | T11 is not blocked; defaults apply at 02:15. T14/T15 wait for T10, not for these answers. |
| Q2, Q4, Q5 and Q8 said "will keep it flagged" although the plan gives defaults | Defaults added from the plan (clip choice in the mock, demo laptop, T15 outsider plus Mridul, draft from the local smoke list) |
| Consent question covered the video cook (T17, deferred) | Narrowed to the T15 outsider |
| AWS question was about the video | Reworded for the T18 claims check |
| Header time fixed at 01:35 | Placeholder for the real send time |

**Checks:**
- Every task ID, due time and owner matches `TEAM.md` on `origin/main` at `d15efff`.
- Every flag ID matches `docs/SACHI-IMPLEMENTATION-PLAN.md` § 2.
- No teammate file was edited. The only files touched in this phase are this file and Sachi's own plan (T17 deferral noted).
- There is no personal data beyond the first names already in `TEAM.md`.

## 6. Exit checklist

- [x] Requirements and dependencies reviewed against GitHub (01:32 IST)
- [x] Message drafted, reviewed and corrected
- [x] Answer log ready
- [ ] Message sent by Sachi (not confirmed here)
- [x] Mock location (F2): default `web/mock/` used. No answer from Claude yet. Claude's PR #5 builds the real UI in `web/` and does not use `web/mock/`, so there is no clash.
- [x] Sachi approved Phase 0 at 01:40 IST; Phase 1 started with the defaults. The T11 "doing" status in `TEAM.md` was deferred, because PR #5 rewrites that row (Phase 1 report, F21). PR #5 has since merged; the row is still unchanged.
