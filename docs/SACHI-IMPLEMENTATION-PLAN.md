# Sachi Jha · Personal implementation plan

Status: **approved by Sachi, 01:32 IST**. Phase 0 approved 01:40 IST. **Phase 1 (T11) technically complete; awaiting Sachi's manual review and Mridul's review** (final report: `docs/sachi/phase-1-final-report.md`; decisions: `docs/sachi/phase-1-decisions.md`). Each phase starts only after Sachi approves the previous one.

**Update, 20 Dec:** PR #5 is now **merged into `main`**. T11 on `main` includes a Strands trace panel (due 06:30) and a later task to wire the screens to the WebSocket events after T04 (`PLAN.md`). Updating this plan for those waits for Sachi's decision.

**Change, 02:10 IST:** Claude's PR #5 (`w/claude/core`, unmerged at that time) rewrites `TEAM.md` and `PLAN.md`: T11 adds a Strands trace panel and wiring into `web/`, the demo laptop is Mridul's, and the clips come from `references/contracts/cases.json`. These are flags F20–F26 in the Phase 1 report. This plan was not changed while PR #5 was open (see the update above).

**Change, 01:32 IST (Sachi):** T17 (demo video) is deferred and out of scope until Sachi reopens it. Phase 4 and every T17 item in Phase 2 (storyboard, OBS test) are on hold. Active scope: T11, T14, T15 and the T18 claims-and-evidence check.
Written 20 Dec 2026, 01:30 IST, against `main` at `d15efff`. Submit target 21:00 IST.
Scope: only the tasks `TEAM.md` gives Sachi. Mridul's, Varun's and Claude's tasks appear only as dependencies.

## 1. Verified assignments

Checked in `TEAM.md` (task board and "Per-person view"), `AGENTS.md` (role table) and `.claude/agents/`.

| ID | Task (TEAM.md wording) | Owner | Due (IST) | Depends on | Done when |
|---|---|---|---|---|---|
| T11 | Screens and copy: consent, recording state, question card, recipe with history and play button; accessibility | Sachi | 06:00 | T01 (done) | Mock in `web/` reviewed by Mridul; 44 px targets, visible focus |
| T14 | QA: run gates and 12-clip smoke test; report with denominators | Sachi | 12:00 | T10, T12 | Smoke table in `MEMORY.md`; zero silent wrong updates on the core path |
| T15 | Outsider usability check (someone who has not seen the app) | Sachi | 12:00 | T10 | Notes on where they hesitated |
| T17 | Video: storyboard, record first take, edit under 3:00 with labels | Sachi | 14:00 first take, 16:00 final | T16 | Video file approved by Mridul |
| T18 | README, submission text, AI tools disclosure, credits; clean-checkout test | Claude (draft) + **Sachi (check)** | 18:00 | T16 | Clean clone runs; every claim matches the video |

Roles for Sachi (`TEAM.md` → Sachi): `miraaz-design`, `miraaz-qa`, `miraaz-release`.
Role limits that apply:
- Design: edit only `web/` and `docs/`, plus copy strings. Hand server behaviour to Architecture or Development.
- QA: does not edit product code. Never weakens a test or expected state. Files bugs with input, expected, actual and suspected module.
- Release: never makes the repo public, uploads the video or submits. Mridul does T19.

**Finding:** T18 (check only) is also Sachi's, but it was not in the list of four tasks given for this plan. It is included here as a small final phase. Drop it if Mridul says otherwise.

## 2. Flags: unclear or conflicting points

These need an answer from Mridul (or the named person) before or during the work. The plan does not guess them.

| # | Issue | Where it comes from | Affects | Ask |
|---|---|---|---|---|
| F1 | Branch name `sachi/my-tasks` does not follow the convention `w/<name>/<task>` (example given: `w/sachi/consent-screen`). | TEAM.md "How we sync" | All PRs | Keep `sachi/my-tasks` for planning only, and open each PR from `w/sachi/<task>`? |
| F2 | T11 mock must go "in `web/`", but Claude's T04 also builds the "plain web recipe view" in `web/` (`index.html`, `app.js`). Both could edit the same files. | TEAM.md T04, T11; WORKFLOWS.md layout | T11 | Put the mock in `web/mock/` so T04 owns `web/index.html`? |
| F3 | The demo script differs. Repo: 7 lines, starting "Aaj gajar ka halwa bana rahe hain" (`MEMORY.md`, `docs/design.html`). Owner's local handoff (`contracts/cases.json`): 5 lines, no dish line. The baseline `halwa.py` has a third, different 7-line script. | MEMORY.md; local handoff | Mock sample data, QA expected states, video script | Which script is final? The plan assumes the repo's 7 lines. |
| F4 | Which 12 clips? T12 lists categories (Hindi, English, mixed, fan noise, self-corrections, "dahi", negation). The local handoff lists 12 exact sentences with expected outcomes (`contracts/cases.json`, "smoke"). The repo has no per-clip expected states. | TEAM.md T12; local handoff | T14 | Mridul to give the 12 sentences and their expected state with the clips. |
| F5 | Where does the smoke test run? Clips live in `data/clips/` on Mridul's laptop and are never in git. | TEAM.md T12, AGENTS.md rule 7 | T14 | Run T14 on the demo laptop, or share the clips privately? Which laptop is the demo laptop? |
| F6 | Clip policy is open (save only cue clips, or all clips). It changes the consent screen text. | DECISIONS.md Q-2 | T11 copy | Mridul to decide. The mock shows the "voice clips: yes / text only" choice from TEAM-FREEZE. |
| F7 | Who is the cook in the video, and is there separate consent for public audio? An outsider in T15 who speaks also needs consent. | DECISIONS.md Q-3 | T15, T17 | Mridul to name the cook and confirm consent. |
| F8 | Four storyboards exist: `docs/design.html` (7 segments, 2:50), `Miraaz-Agent-Handoff.md` § 13 (7 shots), `Miraaz-Comparison.md` (5 shots), and the local `DELIVERY.md` (5 segments). The handoff marks this "DECISION NEEDED (owner)" (audit M1). | docs/miraaz/* | T17 | Which storyboard is final? The plan proposes `docs/design.html`, the newest. |
| F9 | The AWS proof shown in the video is undecided: Amazon Transcribe or a Strands trace ("DECISION NEEDED", audit H1). `docs/design.html` and D-005 lean to Strands with a local model. | Service plan, handoff § 10 | T17, T18 | Confirm Strands-local, so the video shows the Strands output next to the reducer decision. |
| F10 | Latency pass mark: TEAM-FREEZE says 3 s is a *target*. The handoff (audit M5) proposes p95 under 5 s, "owner to confirm". | TEAM-FREEZE, handoff § 12 | T14 report | Report measured numbers only. Which threshold, if any, is pass/fail? |
| F11 | The QA role "owns fixtures", but T02/T03 (Claude) write the reducer and cue fixtures and tests. | `.claude/agents/miraaz-qa.md`, TEAM.md T02–T03 | T14 | Sachi reviews fixtures and adds smoke cases, but does not take over T02/T03? |
| F12 | Sachi designs the UI (T11) and also runs the accessibility gate (T14). That is a self-review. | AGENTS.md gates | T11, T14 | Ask the T15 outsider or Mridul for a second accessibility check. |
| F13 | T15 notes have no defined location. T14's smoke table goes in `MEMORY.md`, which Varun also edits (T08 table). Edits may conflict. | TEAM.md T08, T14, T15 | T14, T15 | Proposed: notes in `docs/qa/usability-notes.md`; add the T14 table in its own `MEMORY.md` section, rebased just before the PR. |
| F14 | `.gitignore` ignores WAV and `data/` but not video files (`.mp4`, `.mov`, `.mkv`). | .gitignore | T17 | Keep video files outside the repo folder. Suggest Mridul add a video ignore rule (Sachi does not edit shared config). |
| F15 | The repo is already **public**, and it holds `references/TEAM-FREEZE.html` and `docs/miraaz/*`. The owner's local handoff calls these private. TEAM.md still lists "make repo public" as future T19. | GitHub repo settings, local START-HERE.md | T18 check | Mridul to decide. The T18 check reports it; Sachi changes nothing. |
| F16 | `AGENTS.md` and `MEMORY.md` point to `references/TEAM-FREEZE.md`, which does not exist. Only the `.html` is in the repo. | AGENTS.md, MEMORY.md | All | Use `references/TEAM-FREEZE.html`. |
| F17 | The owner's newer local handoff (`PRD.md`, `TECHNICAL.md`, `DELIVERY.md`, `contracts/`) is not in the repo. Its screen list (Home, Consent, Cooking, Clarification, Review, Saved recipe, Evidence drawer) is broader than T11's. | Local handoff | T11, T14 | Treat it as reference only. T11 builds the five TEAM.md screens; the extra PRD screens are optional unless Mridul adds them. |
| F18 | `TEAM.md` setup uses `py -3.13`. This laptop has no `py` launcher, but has Python 3.13.0 installed in the user's local Python folder. | Machine check | Phase 2 setup | Use the full path to create the venv. |
| F19 | `docs/TOOLING.md` lists skills (`design:accessibility-review`, `design:ux-copy`) audited on the owner's setup. They are not confirmed on this laptop. | docs/TOOLING.md | T11 | Do the same checks manually if those skills are missing. |

## 3. Task analysis

### T11 · Screens and copy

**What to do.** Design the screens the cook and the family member see, write every piece of on-screen text in Hinglish and English, and deliver a clickable static mock in `web/` (see F2) that meets the accessibility gate. Screens named by TEAM.md T11 and the design role:
1. **Consent**: what is processed on this device, the optional voice-clip choice (yes / text only), Start, Cancel. Microphone only after consent, never the camera.
2. **Recording state**: persistent "Listening" text (not colour alone), elapsed time, Pause/Resume, Stop, mode label ("Live microphone" or "Prerecorded audio replay"), latest phrase, live recipe card, a "Still listening · processing N phrases" state.
3. **Question card**: one question at a time, for example "Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi?". Shows Confirm/Skip ("Attach to this step?") when an answer is unclear. Recording stays on.
4. **Recipe with history and play button**: steps in order, household units ("2½ chamach"), "Not specified" for unknown amounts, the cue shown before the milk step with ▶, the revision history (2 → 2½ with the original quote), and the carrots shown as unchanged.
5. **Reopen**: a saved-recipe list, enough to reopen the recipe in the demo. (Implied by "Stop, reopen" in the frozen demo.)

**Why.** The judging criteria include design and usability. The demo's two proofs (the correction and the cue) only count if the viewer can see them on screen. The cook may not be comfortable with technology.

**Final output.** A static mock driven by sample data from the frozen demo, a copy list, and a short screen-state spec that Claude (T04) and Varun (T10) can wire to the server.

**Existing files needed.** `references/TEAM-FREEZE.html` (scope, consent copy, question wording, honesty labels). `docs/design.html` (screens, 7-line states, data model field names). `.claude/agents/miraaz-design.md`. `AGENTS.md` (accessibility gate). `MEMORY.md` (7-line demo). Reference only: the local handoff `PRD.md` § 3 (F17).

**Files to create** (pending F2): `web/mock/index.html`, `web/mock/mock.css`, `docs/design/copy.md`, `docs/design/screens.md`.
**Files to modify:** `TEAM.md`, T11 row status only (todo → doing → review), in Sachi's PR, as the sync rules require.
**Will not touch:** `web/index.html`, `web/app.js`, `web/pcm-worklet.js`, anything in `server/`.

**Dependencies.** None blocking (T01 is done). Soft dependencies:
- Mridul: clip policy (F6), culinary wording review (T13 overlaps), demo script (F3), and the review that marks T11 done.
- Claude (T04): the element IDs and state names the real view will use. Agree these in `docs/design/screens.md`.
- Varun (T07/T10): mic states the UI must reflect, such as permission denied, device lost or backlog.

**Needed from teammates.** Answers to F2, F3 and F6. Mridul's 06:00 review.

**Test and completion.** `npx --yes html-validate web/mock/index.html` is clean. Keyboard-only walk-through reaches every control with visible focus. All targets are at least 44 px. Recording state is readable without colour. Layout works at 360 px width with no horizontal scroll. Text contrast meets WCAG AA. Committed changes are announced through an `aria-live` region. Devanagari renders. Mridul reviews it at the 06:00 check-in.

### T14 · QA: gates and 12-clip smoke test

**What to do.** On the integrated build (after T10), run every merge gate in `AGENTS.md`. Run the 12 test clips through the live path and classify each one as first-pass correct, correct clarification, missed or unresolved, silent wrong update, or invalid tool call. Record laptop, models, and warm median and slowest latency. Report with denominators, write the smoke table in `MEMORY.md`, and file bugs.

**Why.** "One silent wrong update on the core path is a no-go." This is the go/no-go signal before the video, and the only honest source for numbers in the README.

**Final output.** A gate report (pass/fail plus command output). A 12-row smoke table in `MEMORY.md`. Bug reports. A plain go/no-go statement.

**Existing files needed.** `AGENTS.md` (gates), `WORKFLOWS.md` § 3, `.claude/agents/miraaz-qa.md`, `references/baseline-pitfalls.csv` (regression cases), `docs/design.html` (acceptance tests), `MEMORY.md` (demo states), the fixtures and tests from T02/T03.
**Files to create:** `docs/qa/smoke-test-plan.md` (plan, expected states, scoring rules), `docs/qa/gate-report.md` (results).
**Files to modify:** `MEMORY.md` (new smoke-table section only, F13), `TEAM.md` (T14 status).
**Will not touch:** any `server/`, `web/` or `tests/` product file, and no fixture's expected state.

**Dependencies.**
- T10 (Claude + Varun, 10:00): the live path must exist.
- T12 (Mridul, 05:00): clips and their expected outcomes (F4, F5).
- T05 (Mridul) and T09 (Varun): so the results show real Strands output.

**Needed from teammates.** The 12 clips with expected states (Mridul). Access to the demo laptop (F5). The exact model and version names (Varun, `MEMORY.md`).

**Test and completion.** All gates reported with real output. 12/12 clips scored, and any skipped clip counted and explained. Latency measured, with cold start separate. Table merged into `MEMORY.md`. A silent wrong update on the core path is reported as **NO-GO**, never softened.

### T15 · Outsider usability check

**What to do.** Watch one person who has never seen Miraaz use it without coaching. Ask them to find the ghee correction and the milk cue, then play the cue. Write down where they hesitated.

**Why.** It tests the design-and-usability criterion with someone who isn't on the team, and it is the evidence for the T16 fix list.

**Final output.** `docs/qa/usability-notes.md`: tasks given, completion yes/no, where they hesitated, quotes about the UI (no personal data), and top three fixes for T16.

**Existing files needed.** The T11 screens, PRD § 6 validation method (reference, F17).
**Files to create:** `docs/qa/usability-script.md`, `docs/qa/usability-notes.md` (location per F13).

**Dependencies.** T10 (working build). A volunteer, and their consent if they speak or are recorded (F7). Mridul agrees the script.

**Test and completion.** Session done. Notes merged. Fixes handed to T16 (Claude + Varun) by 12:00.

### T17 · Demo video

**What to do.** Write the storyboard. Rehearse. Record the first take by 14:00 and the final cut by 16:00, under 3:00. Required in the video:
- The honesty label ("Scripted test lines, processed live" or "Prerecorded audio replay, processed by Miraaz during this take").
- The correction and its screen update in **one continuous shot**.
- The Strands output next to the reducer decision.
- One stated limitation.
- The AWS line, only if true.

**Why.** "Demo video" is a judging criterion, and the submission requires a video under 3:00.

**Final output.** An approved video file, stored outside the repo (F14) and handed to Mridul for upload (T19). Plus `docs/video/storyboard.md` (shots, timings, labels, checklist) and a shot log of what each timestamp shows, used for the T18 claim check.

**Existing files needed.** `docs/design.html` "Demo" section, `WORKFLOWS.md` § 5, `references/TEAM-FREEZE.html` (labels, AWS line, AI disclosure), `.claude/agents/miraaz-design.md` (storyboard owner) and `miraaz-release.md` (video checklist).
**Files to create:** `docs/video/storyboard.md`, `docs/video/shot-log.md`.

**Dependencies.** T16 (all core-path bugs closed, 13:30). The cook and consent (F7). The final storyboard (F8). The AWS proof (F9). The demo laptop with warm models.

**Test and completion.** Duration under 3:00. Every checklist item visible. Correction shown in one shot. Labels on screen. Mridul approves.

### T18 · Check only

**What to do.** After Claude drafts the README and submission text:
- Clone the repo into a new folder, follow the README exactly, run the tests and start the app.
- Compare every README claim with the video's shot log and the measured numbers in `MEMORY.md`.
- Check that the AI tools disclosure names the coding tools actually used, including Claude models.
- Confirm no recordings or secrets are in git history.

**Final output.** `docs/qa/release-check.md`: pass/fail per item, and claims with no evidence. Sachi does not rewrite the README; findings go back to Claude/Mridul.

**Dependencies.** The T18 draft (Claude), the final video (T17), T14 numbers. F15 must be raised, not fixed.

## 4. Phases

Times are IST on 20 Dec. Each phase lists what can run without teammates.

### Phase 0 · Align (01:45–02:15, 30 min) · independent

- **Objective:** get answers to the blocking flags before building anything.
- **Steps:**
  1. Post one message to the team chat with F1–F9 and F13 (handoff-note format from TEAM.md).
  2. Agree with Claude (T04 owner) on the mock location (F2) and the state names to use.
  3. ~~Move T11 to "doing" in TEAM.md.~~ Moved to the start of Phase 1: marking T11 "doing" before Phase 1 is approved would misstate its status.
  4. Record the requirement review and the message in `docs/sachi/phase-0-alignment.md`, with a table to log each answer.
- **Deliverables:** `docs/sachi/phase-0-alignment.md` (requirement review, ready-to-send message, answer log); message sent by Sachi; agreed mock location.
- **Resources:** this plan, TEAM.md.
- **Checklist:** questions posted · F2 agreed or default (`web/mock/`) noted.
- **Validation:** answers recorded later in DECISIONS.md by Mridul. Sachi records nothing on his behalf.

### Phase 1 · T11 screens and copy (02:15–06:00, about 3 h 45 min) · independent

- **Objective:** a reviewed, accessible mock and copy list before the 06:00 check-in.
- **Steps:**
  1. **Screen-state spec** (30 min): `docs/design/screens.md` lists every screen, state and transition, plus the data each needs. Use `docs/design.html` field names: step `ord`, `ingredient`, `qty`, `unit`, `cue_text`, revision `old_value`/`new_value`, question `status`. Include error states: mic denied, paused, catching up, agent pending, clip unavailable.
  2. **Copy list** (40 min): `docs/design/copy.md` holds every string in Hinglish and English with its source (TEAM-FREEZE, design.html). Include the consent text, labels, the question, Confirm/Skip, "Not specified", "Needs confirmation", "Shuru wala ghee ya baad wala?", "Dhai chamach ghee, ya dahi?", and the mode labels. Mark lines for Mridul's culinary review.
  3. **Static mock** (1 h 45 min): `web/mock/index.html` + `mock.css`, no build step, no network and no microphone.
     - A state switcher steps through the 7 demo lines so a reviewer sees each state.
     - Sample data is the frozen demo only. Never present it as a live result: the mock shows a visible "Mock data" banner.
  4. **Accessibility pass** (30 min):
     - Targets and focus: 44 px targets, `:focus-visible` styles, labelled controls.
     - Announcements: an `aria-live="polite"` region for committed changes only, not every partial.
     - Language and fonts: `lang` attributes for Hindi text and a Devanagari-capable font stack.
     - Layout: works at 360 px with no horizontal scroll, and `prefers-reduced-motion` turns off the recording pulse.
     - Contrast: AA.
  5. **Validate and hand off** (20 min): run html-validate, a keyboard-only pass and a narrow-screen pass. Open the PR from `w/sachi/t11-screens` (F1). Mridul reviews at 06:00. Then send Claude the state names for T04.
- **Deliverables:** the 4 files above, PR open, T11 → review.
- **Resources:** TEAM-FREEZE.html, design.html, AGENTS.md gates, `miraaz-design.md`. Node is installed for `npx html-validate`.
- **Checklist:** all 5 screens · every string in `copy.md` · validator clean · keyboard pass · 360 px pass · contrast pass · "Mock data" banner · PR open · Mridul reviewed.
- **Validation:** the commands and manual checks above, with output pasted in the PR.

### Phase 2 · Prepare QA, usability and video (06:00–10:00, about 4 h) · independent, except the inputs noted

- **Objective:** be ready to test and record the moment T10 lands, without waiting.
- **Status (20 Dec, 14:00 IST):**
  - **Approved by Mridul and applied (uncommitted):** P1 question fix with 44 tests, P2 and P3 doc wording, D3 Hindi vocabulary in the mock; T11 review approved. Branch merged level with `main` `062376f` locally (`docs/sachi/phase-2-report.md`).
  - **Not done:** T14 and T15 on the demo laptop; T12 clips; native-reader check; T10, T27, T28 (other owners).
  - **Not done:** storyboard and OBS test (T17 on hold).
- **Steps:**
  1. **Apply T11 review fixes** (30 min).
  2. **QA environment** (30 min): create a venv with the full path to Python 3.13's `python.exe` (`<python313>\python.exe -m venv .venv`, F18), install `requirements-dev.txt`, and dry-run `python -m pytest -q`, `ruff check .` and `mypy server` on current `main` to learn the commands. Do not fix failures in product code.
  3. **Smoke test plan** (60 min): `docs/qa/smoke-test-plan.md` covers:
     - The gate list.
     - The 12-clip matrix: input, starting state, expected state, category (F4).
     - Mandatory controls: the two baseline pitfalls; negation; future intent; "dahi" vs "dhai"; two ghee entries; a new instruction vs a correction; duplicate delivery; the cue controls ("Pyaaz bhuno. Ab tamatar daalo." asks; the golden-onion sentence does not; opening "Ab gajar daal ke bhuno" does not).
     - The latency fields: speech end → final → agent → commit → screen, and cold start separate.
     - A result table template and a bug template.
  4. **Usability script** (30 min): `docs/qa/usability-script.md`. Consent line, 4 tasks (start a recording, find the ghee change, find the milk cue, play it), what to observe, no coaching rule, no personal data in notes.
  5. **Storyboard and recording setup** (60 min): `docs/video/storyboard.md` covers:
     - Segments and timings, ending under 2:50.
     - Exact on-screen labels, the AWS line kept conditional on F9, and the limitation to show.
     - The pre-flight checklist: warm models, close notifications, 1080p, mic level.
     - A 30-second OBS test recording (OBS Studio is installed on this laptop) to check audio and readability, deleted after the check.
  6. **Fixture review** (30 min, optional, F11): read the T02/T03 fixtures as they merge and report gaps to Claude, without editing them.
- **Deliverables:** venv ready · smoke plan · usability script · storyboard · recorder tested.
- **Checklist:** each of the above merged in a docs PR (`w/sachi/qa-video-prep`) · F4/F5/F7/F8/F9 answered or still flagged.
- **Validation:** Mridul reads the expected states in the smoke plan (they are culinary judgments). The storyboard timings add up to under 3:00.

**10:00 check-in (coordination):** confirm T10 passes the 7-line script, that the clips (T12) exist and where, which laptop to use, and Varun's model and ASR versions.

### Phase 3 · T14 QA and T15 usability (10:00–12:00, 2 h) · blocked on T10 and T12

- **Status (20 Dec, Phase 3 prep):**
  - **Prepared, uncommitted:** gate report and results templates, `summarize_eval.py`, `repo_scan.py`, T11 keyboard check (81/81 walks, 20/20 scenario checks), T18 claims inventory. Tracker: `docs/qa/phase-3-readiness.md`; report: `docs/sachi/phase-3-report.md`.
  - **Not run:** T14 and T15 (demo laptop, T10, T12, participant). **Not done by others:** T10, T12, T27, T28.
  - **Changed from the plan above:** gate results go in `docs/qa/gate-report.md` (template ready) and the results PR waits until PR #21 is merged. Step 2 uses `scripts.evaluate` and never records transcripts.

- **Objective:** a go/no-go with real numbers, plus outsider notes, by 12:00.
- **Steps:**
  1. **Gates** (20 min): pull `main`, reinstall if requirements changed, run all gates, and paste the outputs into `docs/qa/gate-report.md`.
  2. **12-clip smoke** (50 min): on the agreed laptop (F5), warm the models, run each clip once and record the transcript, proposal, final state, category and latency. Run a duplicate-delivery check.
  3. **Report** (15 min): add the smoke table to `MEMORY.md` with denominators. Write a one-line go/no-go. File each failure with input, expected, actual and suspected module (Varun for ASR/agent, Claude for reducer/cue/UI).
  4. **T15 session** (30 min, 11:15–11:45, can overlap step 3): run the script with the outsider and capture hesitations.
  5. **Usability notes** (15 min): `docs/qa/usability-notes.md`, top three fixes to Claude + Varun for T16.
- **Deliverables:** gate report · smoke table · bugs · usability notes · go/no-go.
- **Checklist:** 12/12 scored or explained · latency recorded · no product file edited · PR `w/sachi/t14-t15-results` open · T14 and T15 → review.
- **Validation:** numbers come only from these runs. Text-only and audio results are kept separate.

### Phase 4 · T17 video (12:00–16:00, 4 h) · first take blocked on T16 (13:30)

- **Objective:** an approved video under 3:00 by 16:00.
- **Steps:**
  1. **Rehearsal** (12:00–13:30): walk the storyboard on the current build, time each segment and fix the script, not the code.
  2. **Take 1** (13:30–14:00): pre-flight checklist, record, keep the correction in one continuous shot.
  3. **14:00 check-in:** Mridul reviews take 1. List what to change.
  4. **Final** (14:30–16:00): retake if needed, edit (trim only, cooking-time cuts labelled), add labels, export, and check the duration is under 3:00. Fill `docs/video/shot-log.md` with what each timestamp shows. Keep the file outside the repo (F14).
  5. **16:00:** Mridul approves. Hand the file to Mridul for T19.
- **Deliverables:** final video file (not in git) · `shot-log.md`.
- **Checklist:**
  - Duration under 3:00.
  - Take label visible.
  - Correction in one shot.
  - Strands output and reducer decision visible.
  - Carrots shown unchanged.
  - Cue played after reopen.
  - One limitation shown.
  - AWS line only if true.
  - Mridul approved.
- **Validation:** watch the full export once at 1× and tick the checklist.

### Phase 5 · T18 check (16:00–18:00, about 1 h 30 min) · blocked on the README draft

- **Objective:** confirm a stranger can run it and that every claim is backed.
- **Steps:**
  1. Clone into a new empty folder outside the repo, follow the README literally, and record every command and its output.
  2. Build a claims list: each README and submission claim → video timestamp (shot log) or `MEMORY.md` number. Mark the ones with no evidence.
  3. Check the AI-tool disclosure, the credits and licences, and that `git log` holds no recordings, keys or personal data. Report F15.
  4. Write `docs/qa/release-check.md` and send the findings at the 18:00 check-in.
- **Checklist:** clean clone runs · every claim backed or flagged · disclosure complete · history clean.

## 5. What I can do alone vs. what waits

- **Can start now, alone:** Phase 0, all of Phase 1 (T11), and all of Phase 2 except the culinary sign-off of expected states.
- **Waits for Mridul:** T11 review (06:00); F3, F4, F6, F7, F8, F9 answers; the T12 clips; video approval (16:00); T19 upload and submit.
- **Waits for Claude + Varun:** T10 working path (10:00) before T14/T15; T16 fixes (13:30) before take 1; the README draft before T18.
- **Waits for Varun only:** model and ASR names and versions for the smoke report; triage of ASR or agent bugs.

## 6. Claude model allocation

Principle: use **Haiku** for mechanical, checkable work. Use **Sonnet** for normal building and writing. Use **Opus** only where a mistake is costly or the reasoning is subtle: expected states, honesty of claims, Hindi wording. Tasks marked *human* need a person, so no model is assigned. Current models: Opus 5.5, Sonnet 5.5, Haiku 5.5.

| Task / subtask | Model | Why |
|---|---|---|
| Phase 0 · flag message to team | Haiku | Summarising an existing list; fast and cheap |
| T11 · screen-state spec | Sonnet | Structured design reasoning, moderate length |
| T11 · Hinglish/English copy | Opus | Tone and meaning in two languages; consent and question wording carry privacy and culinary weight; short output keeps cost low |
| T11 · static HTML/CSS mock | Sonnet | Strong front-end code at good speed; Opus is not needed for a static page |
| T11 · accessibility review | Sonnet | Checklist-driven review that still needs judgment (focus order, live regions) |
| T11 · fixing validator warnings | Haiku | Mechanical, verified by the tool |
| T11 · PR description | Haiku | Summary of known changes |
| Phase 2 · venv setup and dry-run | Haiku | Running commands and reading output |
| T14 · smoke-plan expected states | Opus | Deciding the correct state for a correction, negation or cue is where silent wrong updates hide; highest cost of error |
| T14 · test plan structure and templates | Sonnet | Standard QA documentation |
| T14 · running gates and recording output | Haiku | Execute and paste; the tools decide pass/fail |
| T14 · classifying each clip result | Sonnet | Compares expected vs actual state; escalate unclear cases to Opus |
| T14 · bug reports with suspected module | Sonnet | Needs some code reading; Opus only for a failure that is hard to place |
| T14 · go/no-go statement | Opus | Final judgment that controls the video; must not be softened |
| T15 · usability script | Sonnet | Task design for a non-technical user |
| T15 · running the session | *human* | Sachi observes a real person |
| T15 · turning notes into a fix list | Haiku | Summarising Sachi's notes |
| T17 · storyboard and timings | Sonnet | Creative structure with fixed constraints |
| T17 · recording, editing | *human* | Done in OBS and an editor by Sachi |
| T17 · shot log | Haiku | Formatting Sachi's timestamps |
| T18 · clean-clone run | Haiku | Following steps and recording output |
| T18 · claims vs evidence check | Opus | Honesty of public claims; one false claim can hurt judging |
| T18 · release-check report | Sonnet | Clear write-up of findings |

Expected spend: mostly Sonnet and Haiku. Opus is used for four short, high-stakes items (copy, expected states, go/no-go, claims check), plus any unclear clip result or hard-to-place bug escalated from Sonnet.

## 7. Execution order

1. **First, now:** Phase 0. Send the flags, agree the mock location.
2. **Second, by 06:00:** Phase 1 (T11). Mock, copy, accessibility; review with Mridul at the **06:00 check-in**.
3. **Third, 06:00–10:00:** Phase 2 prep: smoke plan, usability script, storyboard, venv. Confirm readiness at the **10:00 check-in** with Mridul (clips, laptop) and Varun (versions).
4. **Fourth, 10:00–12:00:** Phase 3 (T14 + T15). Go/no-go and fix list to Claude + Varun by 12:00.
5. **Fifth, 12:00–16:00:** Phase 4 (T17) — **on hold since 01:32 IST**; skip to the sixth step until Sachi reopens T17. Take 1 reviewed at the **14:00 check-in**; final approved by Mridul at 16:00.
6. **Sixth, 16:00–18:00:** Phase 5 (T18 check). Findings at the **18:00 check-in**. Mridul then runs T19.

**If T10 is late:** move the T15 session after T14, keep the 12:00 report honest about what could not be tested, and tell Mridul at once. The T17 first take moves only when Mridul agrees; there is no slack after 16:00.

## 8. Self-review of this plan

- Every task and due time is copied from TEAM.md. Nothing assigned to Mridul (T05, T06, T12, T13, T19), Varun (T07–T09) or Claude (T02–T04, T10, T16, T18 draft) is taken on.
- New files are only under `docs/` and `web/mock/`. The only shared files edited are `TEAM.md` (own status rows) and `MEMORY.md` (the T14 table), both required by TEAM.md.
- Assumptions are labelled as flags, not decided: F2 location, F3 script, F8 storyboard.
- Risk: the timeline leaves 2 hours between T10 (10:00) and the T14/T15 due time (12:00). Any slip in T10 compresses QA. The plan front-loads all preparation into Phases 1–2 so QA is only execution.
- Not verified yet: the `design:*` skills on this laptop (F19), html-validate's first download, the OBS audio setup, and whether the venv installs cleanly on this laptop's 7.9 GB of free space.
