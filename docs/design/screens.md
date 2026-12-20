# Miraaz screens: states, controls and handoff (T11)

## 1. Purpose and status

Status: **draft, Phase 1, owner Sachi (Design role).** Handoff to Claude (T04, owns `web/index.html` and `web/app.js`) and Varun (T10, wiring). Mridul reviews.

This file says what each screen shows, in which states, with which controls. It does not contain the wording. Every piece of text is a copy key from `docs/design/copy.md`. Element IDs and `data-state` names are **proposals**; T04 may rename them (section 7).

Sources, in priority order: `references/TEAM-FREEZE.html`, `docs/design.html` (workflow, data model), `MEMORY.md` (7 lines), `AGENTS.md` (accessibility gate). Items taken from the owner's local PRD or TECHNICAL files are marked "(PRD, reference)". They are not in the repo and are not binding.

Defaults used while team answers are pending:
- Demo script is the repo's 7 lines (`MEMORY.md`). The dish line sets the title; it is not a step. Milk is step 3.
- The mock lives in `web/mock/`. T04 owns `web/index.html` and `web/app.js`.
- Consent offers "Save voice clips: yes / text only" (`consent.clips_*`). Clip policy (DECISIONS Q-2) is still open.
- T17 (video) is out of scope.

Rules that apply everywhere: no millilitres, no milk amount, no cook time, no percentages. Mock, replay and text modes are always labelled (`mode.*`). Nothing is shown as a live agent result unless it was.

## 2. Screen inventory

| Id | Screen | Who uses it | Primary task | Entry | Exit |
|---|---|---|---|---|---|
| H | Home / reopen list | Cook, family member | Start a recording or reopen a recipe | App open; after delete; after leaving Recipe | Record -> C; open a row -> R |
| C | Consent | Cook | Understand what is processed; choose clips yes or text only; Start | Record button on H | Start -> Rec; Cancel -> H |
| Rec | Recording (cook's screen) | Cook | Cook and talk; see that Miraaz is listening | Start on C | Stop -> R (or H if nothing was captured, see 5) |
| Q | Question card (inside Rec) | Cook | Answer or skip one question | `question` event | Answered, skipped, or Stop |
| R | Recipe | Family member | Read the recipe, hear the cook's cue, see what changed and why | Stop on Rec; open a row on H | Back -> H |

Optional, not in T11: Review-before-save, Evidence drawer, separate Clarification page (PRD, reference). The Evidence drawer is covered here only as the collapsed "How this was decided" detail.

Region order is the reading order and the keyboard order. Every screen has a skip link (`#skip-main`) and one `<h1>`.

## 3. Screens

Common to all: a header with `#app-name` (`app.name`) and, whenever the data is not a real live mic take, `#mode-banner` (`mode.mock_banner`, plus `mode.replay` or `mode.text`). Controls are at least 44 x 44 px. Focus ring is visible on every control. State is never shown by colour alone.

### 3.1 H: Home / reopen list

Reads: `sessions.dish`, `sessions.started_at`, `sessions.stopped_at`. A session with `stopped_at` set and no pending work is saved; otherwise incomplete (see 5.8).

Regions, top to bottom: header; `<h1>` (`home.title`); primary button; list heading (`home.recent_heading`); list or empty message.

| Element id | Control | Accessible name (key) | Notes |
|---|---|---|---|
| `home-record` | Button | `home.record_button` | First in tab order. |
| `home-list` | `<ul>` | `home.recent_heading` | Newest first. |
| `home-row-<id>` | Button (whole row opens R) | row text: dish + status key | Status text is `home.status_saved` or `home.status_incomplete`, as words, not colour. |
| `home-delete-<id>` | Button | `home.delete` plus the dish name | Separate from the row. Opens the confirmation. |
| `home-delete-dialog` | `role="alertdialog"` | `home.delete_confirm` | Focus moves to "No". |
| `home-delete-yes` / `home-delete-no` | Buttons | `home.delete_yes` / `home.delete_no` | "No" is the default focus. Escape = No. |

| State (`data-state` on `#screen-home`) | Trigger | Visible | aria-live |
|---|---|---|---|
| `empty` | No sessions | `home.empty`, record button | none |
| `list` | One or more sessions | Rows with status words | none |
| `confirm-delete` | Delete pressed | Dialog over list | Dialog announces `home.delete_confirm` (role gives it) |
| `deleted` | Yes pressed | Row gone; focus on the next row or on `home-record` | `home.deleted` (design default D-S3) |

### 3.2 C: Consent

Reads: nothing from the database. Writes (on Start): `sessions.clips_allowed` from the choice.

Regions: `<h1>` (`consent.title`); processing statement (`consent.processing`); clips question as a `<fieldset>` with `<legend>` (`consent.clips_question`) and two radios; retention note (`consent.retention`); mic hint (`consent.mic_hint`); buttons.

| Element id | Control | Name (key) | Notes |
|---|---|---|---|
| `consent-clips-yes` | Radio | `consent.clips_yes` | Not preselected. Start stays disabled until one is chosen (Q4). |
| `consent-clips-text` | Radio | `consent.clips_text_only` | |
| `consent-start` | Button | `consent.start` | Browser mic prompt appears only after this is pressed. No camera, ever. |
| `consent-cancel` | Button | `consent.cancel` | Returns to H. No mic request. |

| State | Trigger | Visible | aria-live |
|---|---|---|---|
| `choosing` | Screen opens | Text, fieldset, Start disabled | none |
| `ready` | A radio chosen | Start enabled | none |
| `requesting-mic` | Start pressed (live mic mode only) | Start disabled, `rec.listening` is not yet shown | none; the browser's own prompt speaks |
| `denied` | Browser says no | Stay on C, show `rec.mic_denied` in `#consent-error` | `rec.mic_denied` (polite) |

In replay or text mode there is no mic prompt. The mode label is still shown on C so the choice is made knowing the mode.

### 3.3 Rec: Recording (cook's screen)

Reads: `sessions.dish`, `sessions.revision`, `utterances.text`, `utterances.status`, `utterances.start_ms/end_ms`, `steps.*` (live recipe card), `questions.*` (for Q).

Regions, top to bottom:
1. Status strip: `#rec-status` (text), `#rec-elapsed` (`rec.elapsed_label`), `#rec-mode` (`mode.*`).
2. Opening prompt `#rec-opening` (`rec.opening_prompt`), shown until the dish is set (S2).
3. Question card slot `#question-card` (3.4), when open.
4. Latest phrase `#rec-latest` (`rec.latest_label`). Shows the last finalized utterance. Partial text, if the server sends any, is visual only and never announced.
5. Catching-up line `#rec-backlog` (`rec.catching_up`), only when behind.
6. Live recipe card `#recipe-card` (`rec.card_heading`): dish title, then steps in order with qty, unit, action. Unknown quantity shows `recipe.not_specified`. A corrected entry shows `recipe.corrected_badge`.
7. Controls: Pause/Resume, Stop. Fixed at the bottom, thumb reachable.

| Element id | Control | Name (key) | Notes |
|---|---|---|---|
| `rec-pause` | Button, becomes Resume | `rec.pause` / `rec.resume` | `aria-pressed` not used; the name changes. |
| `rec-stop` | Button | `rec.stop` | Never auto-focused. No confirmation dialog (one press), but see state `stopping`. |
| `rec-status` | Plain text (no `role="status"`, see 6) | `rec.listening` or `rec.paused` | Always visible. Text first; an icon may follow. State changes are announced only through `#live-region`, so nothing is read twice. |
| `recipe-card` | `<section>` labelled by `rec.card_heading` | | Cook-facing, large text. |
| `pending-<utterance_id>` | Marker inside `#rec-latest` | `rec.pending` | See 5.5. |
| `gap-<n>` | Marker in the timeline of phrases | `rec.gap` | See 5.6. |

| State (`data-state` on `#screen-rec`) | Trigger | Visible | aria-live |
|---|---|---|---|
| `listening` | Mic live, not paused | `rec.listening`, elapsed time ticking | `rec.listening` once on entry (polite). The elapsed counter is not live. |
| `paused` | Pause pressed | `rec.paused`, Resume replaces Pause, timer stopped (design default D-S5: elapsed time counts recorded time only) | `rec.paused` once |
| `catching-up` | `backlog` event with N > 0 | `rec.catching_up` with N | Announced once when it starts and once when it clears. Not on every N change. |
| `agent-pending` | Agent timeout or invalid output after one retry | Marker `rec.pending` on that phrase | `rec.pending` once |
| `gap` | `gap` event | Marker `rec.gap` | `rec.gap` once |
| `mic-lost` | Device error mid-take | `rec.mic_lost`; Stop stays enabled | `rec.mic_lost` via `#live-alert` (assertive) |
| `stopping` | Stop pressed | `rec.stopping`; controls disabled | `rec.stopping` |
| `stop-incomplete` | Stop with pending work | `rec.stop_incomplete`, `rec.save_incomplete` choice | `rec.stop_incomplete` |

Committed changes announce through `#live-region` (`aria-live="polite"`): `live.step_added`, `live.corrected`, `live.question`, `live.cue_attached`, `live.saved`. See section 6.

### 3.4 Q: Question card (inside Rec)

Reads: `questions.text`, `questions.status`, `questions.target_step_id`, and the candidate answer utterance's `utterances.text`.

The card sits above the latest phrase. The mic stays live and `#rec-status` stays visible. One question at a time. The card does not take focus automatically; it is announced through the live region (`live.question`). Focus moves in only if the cook presses the "go to question" key or tabs there (keyboard order puts the card first after the status strip).

| Element id | Control | Name (key) | Notes |
|---|---|---|---|
| `q-label` | Text | `q.label` | Says Miraaz is asking. |
| `q-text` | Text (`lang="hi"` in हिंदी mode) | `questions.text` from the server; the milk question is `q.milk_cue` | The server text is shown as is. |
| `q-hint` | Text | `q.answer_hint` | Tells the cook they can just answer aloud. |
| `q-skip` | Button | `q.skip` | Marks the question skipped. Never asked again. |
| `q-quote` | Blockquote | candidate answer text | Only in `confirm` state. |
| `q-attach-prompt` | Text | `q.attach_prompt` | |
| `q-confirm` | Button | `q.confirm` | |
| `q-attach-skip` | Button | `q.skip` | Leaves the cue unknown. |
| `q-choice-a` / `q-choice-b` | Buttons | see variants | Only in the variants below. |

| State (`data-state` on `#question-card`) | Trigger | Visible | aria-live |
|---|---|---|---|
| `hidden` | No open question | Nothing | none |
| `asked` | `question` event | Label, text, hint, Skip | `live.question` |
| `confirm` | Answer captured but match unclear | Quote, `q.attach_prompt`, Confirm, Skip | `q.attach_prompt` |
| `answered` | Cue attached (`commit` of answer) | Card closes; step 3 shows the cue | `live.cue_attached` |
| `skipped` | Skip, timeout, Stop | Card closes; short `q.skipped` note stays one line in the card slot | `q.skipped` |
| `ambiguous-target` | Two plausible ghee entries (TEAM-FREEZE) | Question `q.which_ghee`; buttons `q.ghee_first` and `q.ghee_later`; Skip | `live.question` |
| `ambiguous-dahi` | ASR may have heard dahi for dhai | Question `q.dahi_or_dhai`; buttons `q.dhai_ghee` and `q.dahi`; Skip. No change is applied while this is open. | `live.question` |

A question is never shown twice (`questions.status` open, asked, answered, skipped, expired). Unrelated speech while a question is open goes on as narration and does not close the card.

### 3.5 R: Recipe (family member's screen)

Reads: `sessions.dish`, `sessions.clips_allowed`, `sessions.revision`, `steps.ord/action/ingredient/qty/qty_max/unit/cue_text/cue_utterance_id`, `utterances.clip_path/text/start_ms/end_ms`, `revisions.old_value/new_value/utterance_id/decided_by`, `questions.text/status`.

Regions, top to bottom: header and Back; `<h1>` dish (`recipe.heading`); mode banner if applicable; ingredients (`recipe.ingredients_heading`); steps (`recipe.steps_heading`) with cue before the milk step; history (`recipe.history_heading`); open items (`recipe.open_items_heading`).

- Quantities use household units: `qty` + `unit` (for example 2½ chamach). If `qty_max` is set, show a range. If `qty` is null, show `recipe.not_specified`. Never convert units.
- **Cue.** Placed immediately before the milk step, labelled `recipe.cue_label`. It shows the cook's words (`steps.cue_text`) and a ▶ button (`recipe.play_cue`) when `clip_path` exists and `clips_allowed` is true. If `clips_allowed` is false, show `recipe.text_only` instead of the button. If a clip is expected but missing or fails to play, show `recipe.clip_unavailable` and keep the text.
- **Carrots** show `recipe.unchanged` next to the step, because the correction touched only ghee.
- **History** lists each revision: `recipe.history_row` with old value, new value and time, and the original words (`recipe.original_words`) quoted from `utterances.text`. Corrected ingredient also shows `recipe.corrected_badge`.
- **Open items** list anything unresolved: a question skipped or expired, a step marked `recipe.needs_confirmation`, and milk amount `recipe.not_specified`.
- **Details** `#recipe-details` is collapsed by default. Its toggle is `recipe.details_toggle`. Inside, each revision shows `decided_by` as `recipe.decided_agent` or `recipe.decided_rules`. The raw proposal is not shown on this screen.

| Element id | Control | Name (key) | Notes |
|---|---|---|---|
| `recipe-back` | Button | `nav.back` | Design default D-S4. |
| `cue-play` | Button | `recipe.play_cue` | 44 px. Toggles to stop while playing; name stays. |
| `cue-text` | Text; mock v5: a `.hi` (Devanagari) and `.en` (translation) pair | `recipe.cue_label` | |
| `history-list` | `<ol>` | `recipe.history_heading` | |
| `history-row-<revision_id>` | `<li>` | `recipe.history_row` | Order, oldest first. |
| `recipe-details` | `<details>` | `recipe.details_toggle` | Closed on load. |

| State (`data-state` on `#screen-recipe`) | Trigger | Visible | aria-live |
|---|---|---|---|
| `loading` | Open | Heading, nothing else | none |
| `ready` | Data loaded | All regions | none (page load is not announced) |
| `cue-playing` | ▶ pressed | Button shows playing state in text | none |
| `cue-text-only` | `clips_allowed` false | `recipe.text_only` in place of ▶ | none |
| `cue-unavailable` | Clip missing or error | `recipe.clip_unavailable` | `recipe.clip_unavailable` (polite) |
| `incomplete` | Session saved incomplete | `home.status_incomplete` near heading; open items listed | none |

## 4. Demo walkthrough states

Spoken lines are the repo's 7 lines. "Announce" is the text sent to `#live-region`.

| State | Spoken line | Exact visible state | aria-live announcement | Copy keys |
|---|---|---|---|---|
| S0 | (none) | H, `data-state=list` or `empty`. Mode banner shown. | none | `app.name`, `mode.mock_banner`, `home.title`, `home.record_button`, `home.empty` or `home.recent_heading` |
| S1 | Line 1: consent, then Start | C, `choosing` then `ready` after a choice. Clips choice visible, Start enabled once chosen. | none | `consent.title`, `consent.processing`, `consent.clips_question`, `consent.clips_yes`, `consent.clips_text_only`, `consent.retention`, `consent.mic_hint`, `consent.start`, `consent.cancel` |
| S2 | (Miraaz asks) | Rec, `listening`. Status text, elapsed time, mode label, Pause, Stop. Opening prompt shown. Card empty. | `rec.listening` | `rec.listening`, `rec.elapsed_label`, `rec.pause`, `rec.stop`, `rec.opening_prompt`, `mode.live` or `mode.replay` or `mode.text` |
| S3 | Line 2: "Aaj gajar ka halwa bana rahe hain." | Card title is the dish. No ingredient entry. Latest phrase shows the line. Opening prompt gone. | `rec.title_set` (design default D-S2; the title is not a step) | `rec.latest_label`, `rec.card_heading`, `rec.title_set` |
| S4 | Line 3: "Do chamach ghee daala." | Card step 1: ghee, 2 chamach. | `live.step_added` | `live.step_added`, `rec.card_heading` |
| S5 | Line 4: "Ab gajar daal ke bhuno." | Card step 2: carrots, bhuno. Ghee still 2 chamach. No question card. | `live.step_added` | `live.step_added` |
| S6 | Line 5: "Jo ghee pehle daala tha, woh do nahi, dhai chamach tha." | Ghee shows 2½ chamach with `recipe.corrected_badge`. History row 2 -> 2½ with the quote and time. Carrots unchanged. No second ghee entry. | `live.corrected` | `live.corrected`, `recipe.corrected_badge`, `recipe.unchanged`, `recipe.history_row`, `recipe.original_words` |
| S7 | Line 6: "Ab doodh daalo." | Card step 3: milk, `recipe.not_specified`. After about 3 s of quiet, question card `asked`. | `live.step_added`, then `live.question` | `live.step_added`, `recipe.not_specified`, `live.question`, `q.label`, `q.milk_cue`, `q.answer_hint`, `q.skip` |
| S8 | Line 7: the cook's answer ("Chamach se beech mein raasta banao...") | Clear match: card closes, cue attached to step 3. Unclear match: `confirm` variant with the quote, Confirm and Skip; the cue attaches only after Confirm. Milk amount still `recipe.not_specified`. | `live.cue_attached` (after Confirm in the unclear variant) | `q.attach_prompt`, `q.confirm`, `q.skip`, `live.cue_attached`, `recipe.not_specified` |
| S9 | Stop, then reopen from H | Rec `stopping`, then R. Cue shown before the milk step with ▶ (or text only, or unavailable). Ghee history 2 -> 2½ with quote and time. Carrots `recipe.unchanged`. Details collapsed. Open items empty or the skipped question. | `rec.stopping`, then `live.saved` | `rec.stop`, `rec.stopping`, `live.saved`, `home.status_saved`, `recipe.heading`, `recipe.cue_label`, `recipe.play_cue`, `recipe.history_heading`, `recipe.history_row`, `recipe.original_words`, `recipe.unchanged`, `recipe.details_toggle`, `recipe.decided_agent` or `recipe.decided_rules` |

Notes on the table: in S6 the "decided by" value (agent or rules) lives inside the collapsed details. The demo shows the Strands output next to the reducer decision on the trace view, not on this screen. In S8 the cue is attached to step 3 per the frozen demo (MEMORY line 7), although the question was asked on the transition into milk. Treat "step 3" as the milk step in this spec; see Q7.

## 5. Error and edge states

| # | Case | Where | What the person sees | Announced | Rule |
|---|---|---|---|---|---|
| 5.1 | Mic permission denied | C `denied` | `rec.mic_denied` on C. Start can be pressed again. A text-mode option is shown if the build offers it (Q5). | `rec.mic_denied` | No retry loop. No recording starts. |
| 5.2 | Mic lost mid-take | Rec `mic-lost` | `rec.mic_lost`; status strip no longer says `rec.listening`. Stop enabled. Recorded part is kept. | `rec.mic_lost`, assertive | Never keep showing "Listening" when it is not. |
| 5.3 | Paused | Rec `paused` | `rec.paused`; Resume. | `rec.paused` | No audio is processed while paused. |
| 5.4 | Catching up | Rec `catching-up` | `rec.catching_up` with N. Card may lag; latest phrase still updates. | once at start and clear | Screen stays usable. |
| 5.5 | Agent pending or timeout | Rec `agent-pending` | The utterance shows `rec.pending`. The card does not change for it. | `rec.pending` | A timeout is never agreement. Pending never counts as a Confirm. |
| 5.6 | Gap | Rec `gap` | `rec.gap` marker between phrases. | `rec.gap` | Shown where audio was lost or skipped; no text is invented. |
| 5.7 | Clip unavailable | R `cue-unavailable` | `recipe.clip_unavailable`; cue text stays. | polite | Never show a dead play button. |
| 5.8 | Stop with pending work | Rec `stop-incomplete` | `rec.stop_incomplete` with `rec.save_incomplete`. Session saves as incomplete; H shows `home.status_incomplete`. | `rec.stop_incomplete` | Nothing pending is applied after Stop. Open items list it. |
| 5.9 | Delete confirm | H `confirm-delete` | `home.delete_confirm`, Yes, No. | dialog role | Default focus on No. |
| 5.10 | Nothing captured | Rec -> Stop | Back to H with `rec.empty_stop`; no session is saved (design default D-S1). | `rec.empty_stop` | No empty recipe is created. |

## 6. Accessibility, mapped to the AGENTS.md gate

| Requirement | How this spec meets it | Manual check |
|---|---|---|
| 44 px targets | Every button, radio, row and the ▶ button is at least 44 x 44 px, with 8 px between neighbours. | Measure in dev tools. |
| Visible focus | 3 px outline, not removed on any control. | Tab through every screen. |
| Text, not colour alone | `rec.listening` / `rec.paused`, status words on H, "corrected" and "unchanged" labels, pending and gap markers are all words. Icons only add. | Greyscale screenshot. |
| Labels on all controls | Every control above has a key as its accessible name. Icon-only buttons are not used. Radios sit in a labelled fieldset. | Screen reader or accessibility tree. |
| aria-live only for committed changes | Two regions: `#live-region` (`aria-live="polite"`) and `#live-alert` (`role="alert"`, used only for `rec.mic_lost`). No other element is a live region, so `#rec-status` has no `role="status"`. It receives only `live.*` and the state keys listed above. Partial text, the elapsed timer and N in "catching up" never go there. | Watch the region while a partial appears. |
| Hindi, English and the cook's words | Hindi interface text is Devanagari with `lang="hi"`. English has `lang="en"`. The cook's words keep the script ASR produced; Latin-script ones have `lang="hi-Latn"`. (Mock v5, Sachi's decision of 20 Dec 2026: the mock shows them in Devanagari in हिंदी and translated in English; see `copy-hi-devanagari.md` § 12.) `<html lang>` follows the chosen language, and each element is still marked. Font must render Devanagari. | Check Devanagari renders in both themes at 360 px. |
| 360 px minimum | Single column. No horizontal scroll at 360 px wide. Controls wrap. | Resize to 360. |
| Reduced motion | No auto-motion required. Any pulse or slide is off under `prefers-reduced-motion`. | Toggle the OS setting. |
| Contrast | WCAG AA: 4.5:1 for text, 3:1 for large text and control borders. | Contrast checker on the tokens. |
| Keyboard order | See below. | Keyboard-only walk. |

Keyboard order per screen (first to last):
- H: skip link, `home-record`, each row then its delete button, dialog when open.
- C: skip link, clips radios, `consent-start`, `consent-cancel`.
- Rec: skip link, `rec-status` (not focusable, in reading order), `question-card` controls when present, `rec-pause`, `rec-stop`. The recipe card is read-only and comes after the controls in focus order.
- R: skip link, `recipe-back`, `cue-play`, `recipe-details` toggle, history rows are not focusable.

The recording state must not depend on hearing a sound, and no flashing content is used.

## 7. Handoff to T04 and T10 (proposals; T04 may rename any of these)

**Screen containers:** `screen-home`, `screen-consent`, `screen-rec`, `screen-recipe`. One is visible at a time. `data-state` carries the state names from section 3.

**Shared ids:** `app-name`, `mode-banner`, `live-region`, `live-alert`, `skip-main`.

**Control ids:** `home-record`, `home-list`, `home-row-<id>`, `home-delete-<id>`, `home-delete-dialog`, `home-delete-yes`, `home-delete-no`, `consent-clips-yes`, `consent-clips-text`, `consent-start`, `consent-cancel`, `consent-error`, `rec-status`, `rec-elapsed`, `rec-mode`, `rec-opening`, `rec-latest`, `rec-backlog`, `rec-pause`, `rec-stop`, `recipe-card`, `question-card`, `q-label`, `q-text`, `q-hint`, `q-skip`, `q-quote`, `q-attach-prompt`, `q-confirm`, `q-attach-skip`, `q-choice-a`, `q-choice-b`, `recipe-back`, `cue-text`, `cue-play`, `history-list`, `history-row-<revision_id>`, `recipe-details`.

**`data-state` values:**
- `screen-home`: `empty`, `list`, `confirm-delete`, `deleted`
- `screen-consent`: `choosing`, `ready`, `requesting-mic`, `denied`
- `screen-rec`: `listening`, `paused`, `catching-up`, `agent-pending`, `gap`, `mic-lost`, `stopping`, `stop-incomplete`
- `question-card`: `hidden`, `asked`, `confirm`, `answered`, `skipped`, `ambiguous-target`, `ambiguous-dahi`
- `screen-recipe`: `loading`, `ready`, `cue-playing`, `cue-text-only`, `cue-unavailable`, `incomplete`
- `data-mode` on `body`: `live`, `replay`, `text`, `mock`

Some Rec states can overlap (for example `catching-up` while a question is open). Treat `agent-pending`, `gap` and `catching-up` as flags (`data-flags="catching-up gap"`) and `listening`, `paused`, `mic-lost`, `stopping`, `stop-incomplete` as the single main state. T04 decides how.

**Client events the UI reacts to.** The server message names are T04's and Varun's to define. The list below is what the UI needs to know, with the PRD TECHNICAL names where they match (PRD, reference): `listening` (mic live), `partial` (visual only), `final` (finalized utterance, updates latest phrase), `backlog` (N phrases), `gap`, `proposal` (agent pending or applied, for trace only), `commit` (a revision committed: step added, corrected, or cue attached; drives the live region), `question`, `failed` (agent timeout or invalid; marks pending), `saved` (session stored). Each `commit` should carry `sessions.revision`, the step and the `revisions` row, so the UI never has to guess what changed.

**Mock data for `web/mock/`:** the 7 lines above, with `clips_allowed` both true and false, one `confirm` variant, and one `ambiguous-target` variant. The mock always shows `mode.mock_banner`.

## 8. Open questions (flagged, not decided)

1. **Q1: Demo script.** Repo has 7 lines; the owner's local handoff has 5 lines with no dish line (F3). This spec uses 7. Which is final?
2. **Q2: Clip policy.** Save all clips, or only the cue clip (DECISIONS Q-2)? It changes `consent.retention` and what "Save voice clips: yes" covers.
3. **Q3: Mock location.** `web/mock/` assumed so T04 owns `web/index.html` (F2). Confirm with Claude.
4. **Q4: Preselect a clips choice?** Not preselected here so the choice is explicit. Mridul may prefer a default.
5. **Q5: Text mode on mic denial.** Does the build offer a text fallback to the cook when the mic is denied, or only to the demo operator?
6. **Q6: Stop with nothing captured.** Go to H, or show an empty Recipe? The sources do not say.
7. **Q7: Which step does the cue attach to?** The frozen line says "step 3"; the question is asked after the milk line. TEAM-FREEZE says the cue is attached to the milk step. Confirm it is the same step 3 and that the cue shows before the milk step on R, as T11 requires.
8. **Q8: Does setting the dish title announce anything?** `docs/design.html` says title only, no entry. No `live.*` key covers it.
9. **Q9: Announcing delete.** No key for "deleted". Silence is the default here.
10. **Q10: Back control name.** No key for "Back to recipes".
11. **Q11: Where is the trace view** (Strands output next to the reducer decision, `proposal_json`)? T11 only has the collapsed "How this was decided". Is the trace a separate screen owned by T04 or T10?
12. **Q12: Who reviews accessibility?** Sachi designs and runs the gate (F12). A second check by Mridul or the T15 outsider is suggested.
13. **Q13: Elapsed time while paused.** Stops, or keeps counting? Not stated.
14. **Q14: Open items on R.** Does a skipped question show as an open item, or only an unattached cue? Not stated.

## 8a. Design defaults set in review (Sachi, design role; Mridul may override)

These were open questions in the first draft. They are UI choices inside the design role, so the review settled them with a default instead of leaving them open.

| ID | Was | Default |
|---|---|---|
| D-S1 | Q6 | Stop with nothing captured returns to H with `rec.empty_stop`. No empty session is saved. |
| D-S2 | Q8 | Setting the dish title announces `rec.title_set`, so a screen-reader user knows the dish was heard. |
| D-S3 | Q9 | Deleting announces `home.deleted`. |
| D-S4 | Q10 | Back uses `nav.back`. |
| D-S5 | Q13 | The elapsed timer stops while paused, because it shows recorded time. |
| D-S6 | Q14 | A skipped or expired question shows in "Still unknown" on R, because the gap still exists. |

Still open for Mridul or the team: Q1, Q2, Q3, Q4, Q5, Q7, Q11, Q12.

## 8b. v4 mock additions: language mode and sidebar (design proposal)

These exist only in the mock (`web/mock/ui.js`). T04 may adopt, rename or drop them; the real UI's IDs differ (report flag F23).

- **One language at a time.** `<html data-ui-lang="hi|en">`, default `hi` (D-S7). Chosen on the Home cards (`.lang-card[data-lang]`) or the top-bar switch (`#lang-switch .seg-btn[data-lang]`, v5), all four kept in sync with `aria-pressed`, and remembered in `localStorage` key `miraaz-mock-lang`. CSS hides only *paired* text: a `.hi` with a following `.en` sibling; `.en-only` glosses are hidden in हिंदी mode. `mock.js` fills both spans (`[Hindi, English]`) and announces in the chosen language.
- **"हिंदी" means Hindi in Devanagari** (Sachi's decision, 20 Dec 2026; copy in `copy-hi-devanagari.md`). The card says "देवनागरी में" / "In Devanagari script". Mock v5 (§ 8c, `copy-hi-devanagari.md` § 12): every section follows the language, including the cook's words and the testing card.
- **Sidebar** (`aside#sidebar`): brand, then Home (`data-go="S0"`), Record a recipe (`data-go="S1"`), Saved recipes (`data-go="S0"`, then scrolls to the saved list), Recipe (`data-go="S9"`). (v5: the Settings card with the language switch moved to the top bar.) `aria-current="page"` follows the visible screen: Home → Home, Consent/Recording → Record, Recipe → Recipe. Collapsible to an icon rail at 900 px and wider (`#sb-collapse`, remembered as `miraaz-mock-sidebar-collapsed`). Below 900 px it is a drawer (`#sb-open`/`#sb-close`, Escape, backdrop); the page behind is `inert` while it is open and focus returns to the menu button.
- **Product guard needed:** in the mock, the sidebar can leave a recording mid-way. A real build must confirm or block that.
- **Testing controls** are a grey, off-brand card docked at the bottom of the sidebar, labelled "Testing only", with their own landmark "Testing controls (design mock only)". Current state and Previous/Next stay pinned while the list scrolls. Collapsed sidebar: one icon that expands it. Phones: inside the menu drawer; a state jump closes the drawer and focus never stays in the hidden drawer.

## 9. Keys needed beyond the shared list

These were added to `docs/design/copy.md` during review and are now used above:

| Proposed key | Where | Why |
|---|---|---|
| `nav.back` | R `recipe-back` | Accessible name for Back to the list (Q10). |
| `home.deleted` | H `deleted` | Announcement after delete (Q9). |
| `consent.mic_denied_retry` | C `denied` | Help to press Start again after allowing the mic. `rec.mic_denied` is reused until then. |
| `rec.empty_stop` | Rec | Message when Stop is pressed with nothing captured (Q6). |
| `rec.title_set` | Rec S3 | Optional announcement for the dish title (Q8). |

## 8c. v5 visual update: top bar, theme, photographs (design proposal, 20 Dec 2026)

Mock only, like § 8b. Nothing in `web/` outside `web/mock/` changed; the mock reads the app's fonts and kitchen photographs from `../fonts` and `../kitchen`.

- **Top bar, right:** the language switch (`#lang-switch`, a group named "भाषा" / "Language", two `.seg-btn[data-lang]` buttons) and the theme toggle (`#theme-toggle`, `aria-pressed`, named "गहरी थीम" / "Dark theme", sun or moon icon). The mock banner stays on the left; on phones it wraps to its own row.
- **Theme:** `<html data-theme="light|dark">`. An inline script in `<head>` sets it before first paint from `localStorage` key `miraaz-mock-theme`, else from the system setting; until the person chooses, it follows system changes. Light and dark are two designed palettes (tokens at the top of `mock.css`), not an inversion; both meet WCAG 2.2 AA.
- **Colours (Sachi, 20 Dec 2026):** the sidebar is deep kokum in both themes, as in v4, with the gold Record button in light mode. Dark mode uses plum (`#A24E9A`, white text 5.13:1) for buttons and selection, lavender (`#D9A6F2`) for accents, the live dot and the waveform, an aubergine sidebar and voice panel, and neutrals with a faint plum cast. Orange stays only in light mode.
- **Photographs:** the Home hero shows three of the owner-approved kitchen photographs (`web/kitchen/thali.webp`, `kadhai.webp`, `palak.webp`), decorative (`alt=""`, `aria-hidden`). The sample dish (Gajar ka halwa) has no photograph, so its row and recipe header use no food picture, as the app does for dishes without a cover.
- **Removed:** floating cartoon ingredients, background blobs, the cartoon bowl, 3D card tilt, button shine, blur behind bars and docks.
- **Motion** (only without reduced motion): screens rise in; photographs settle in one after another; theme and language changes cross-fade; the listening dot and waveform keep moving; new recipe steps pop in.
- **Strict language (v5, Sachi's decision):** in हिंदी every visible string, accessible name, announcement and the page title is Devanagari with `lang="hi"`; in English all are English. Exceptions: the language names on the switch and cards (English, हिंदी), their decorative glyphs (Aa, अ), state codes S0–S9 and numbers.
