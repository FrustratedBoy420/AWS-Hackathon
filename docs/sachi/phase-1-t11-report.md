# Phase 1 report · T11 Screens and copy (Sachi)

> Detailed working log. The closing summary is `docs/sachi/phase-1-final-report.md`.

Plan: `docs/SACHI-IMPLEMENTATION-PLAN.md` § 4 Phase 1. Worked 01:41–02:10 IST, 20 Dec 2026, on branch `sachi/my-tasks`. **Not merged into `main`; Mridul merges.**
Defaults used (no team answers yet, per `docs/sachi/phase-0-alignment.md`):
- The repo's 7-line demo.
- The mock in `web/mock/`.
- Consent offers "Save voice clips: yes / text only", with neither preselected.

## 1. Deliverables

| File | What it is | Lines |
|---|---|---|
| `docs/design/screens.md` | Screen-state spec: 5 screens, states, element IDs, `data-state` values, S0–S9 walkthrough, edge states, accessibility mapping, handoff to T04/T10, design defaults D-S1–D-S6, open questions | 298 |
| `docs/design/copy.md` | Every string in Hinglish and English by key (86 keys), copy rules, display rules for units, screen-reader texts, open copy questions Q-C1–Q-C5 | 173 |
| `web/mock/index.html`, `mock.css`, `mock.js` | Static clickable mock: 4 screens + question card, 27 states, mock control panel, deep links `#state=<name>` | 229 / 142 / 271 |
| `web/mock/README.md` | How to open the mock, what it is and is not, list of states | 37 |
| `docs/sachi/phase-1-t11-report.md` | This report | — |

**Open the mock:** double-click `web/mock/index.html`. It needs no server, no install and no network. To jump to a state, add a deep link, for example `index.html#state=S6`.

No teammate file was changed. `TEAM.md` was set to "doing" and then restored to exactly what is on `main` (see § 5, F21). `git status` shows only new, untracked files.

## 2. Checks run and results

| Check | Command or method | Result |
|---|---|---|
| HTML validity | `npx --yes html-validate web/mock/index.html` (v11.4.0) | **0 problems** |
| Script syntax | `node --check web/mock/mock.js` | **OK** |
| No external loads | grep for `http`, `fetch(`, `getUserMedia`, `XMLHttpRequest`, `WebSocket`, `@import`, `url(` | **None** (one hit is a comment saying so) |
| Copy keys match spec | script comparing keys in `screens.md` and `copy.md` | **82/82 used keys defined**, none missing. 4 more keys were added after the mock build. |
| Colour contrast (WCAG AA) | relative-luminance formula, computed independently of the builder's comments | **16/16 pairs pass**, light and dark. Lowest: dark border 5.02:1 (needs 3:1); lowest text 6.31:1 (needs 4.5:1). |
| Reflow at 360 px | headless Edge, mock in a 360 px iframe, screenshots of 11 states | **No horizontal scroll** (`scrollWidth` 345 ≤ 360) |
| Behaviour (scripted, headless Edge) | 26 scripted checks: delete dialog (Yes, Keep, Escape, default focus, focus return); consent hint and Start enabling; question asked, skipped, confirmed; focus after Skip, Confirm and Stop; S6 ghee 2½ with carrots unchanged; Stop → recipe; incomplete recipe tag; exactly two live regions; deep link format | **26/26 pass**, after one fix (§ 3, row 2) |
| Accessibility review | independent read-only review (Claude Sonnet) against `AGENTS.md` gate and WCAG 2.2 AA | 12 findings, **all fixed** (§ 3) |

**Not verified:**
- No real screen reader was used (NVDA, Narrator, VoiceOver).
- No mobile device was used.
- No Safari test was run.
- No keyboard walk-through by a person. Focus behaviour was checked by script only.
- Mridul has not reviewed it yet. That review is the T11 "done when" gate.

Screenshots were kept locally in a temporary folder (not in git).

## 3. Review findings and fixes

| # | Found by | Problem | Fix |
|---|---|---|---|
| 1 | Lead review of spec | `#rec-status` had `role="status"`, so each state change would be read twice with `#live-region`. There was no assertive region for "mic lost". | Spec: one polite `#live-region` + one `#live-alert` (`role="alert"`, mic lost only); no other live regions |
| 2 | Accessibility review, confirmed by test | Delete dialog: after one deletion, Escape or "Keep it" on the next dialog was treated as Yes (stale `returnValue`). In headless Edge the `close` event never fired, so Yes/Keep did nothing. | Yes and Keep now act in their click handlers; Escape uses the dialog's `cancel` event and means Keep. 7 dialog checks pass. |
| 3 | Accessibility review | Focus fell to the page after Skip, Confirm, a choice button, or Stop | Focus moves to the "skipped" note, the "Recipe so far" heading, or the Recording heading. Checked by script. |
| 4 | Accessibility review | The sticky Pause/Stop bar could cover a focused control (WCAG 2.4.11) | `scroll-padding-bottom: 200px`; bar is not sticky on screens under 480 px high |
| 5 | Lead, from screenshots | Deep link `#q-confirm` matched the Confirm button's ID and moved focus onto it | Deep links use `#state=<name>` |
| 6 | Lead, from screenshots | Incomplete recipe listed the cue as "Needs confirmation" but showed it as confirmed | Cue block shows a "Needs confirmation" tag in that state |
| 7 | html-validate | `aria-labelledby` on `<ul>` | Removed (the list has a visible heading above it) |
| 8–15 | Accessibility review (minor) | Missing `lang="hi-Latn"` on Hinglish words; silent "Playing" state; no reason given for the disabled Start; panel headings before h1; double focus ring on radios; missing `color-scheme`; no disclosure marker on the mock panel; Safari list semantics | All fixed as the review proposed |

## 4. Model use (plan § 6)

| Work | Model | Notes |
|---|---|---|
| Screen-state spec | Sonnet | As planned |
| Copy, review of spec, design defaults D-S1–D-S6, bug diagnosis, final checks | Opus (main session) | As planned for copy; review and diagnosis are the "hard to place" cases |
| Static mock build | Sonnet | As planned |
| Validator fix and small edits | Haiku | As planned. One finding was misattributed to the wrong line by the builder, so a validator error survived; caught on re-run. |
| Accessibility review | Sonnet (separate, read-only agent) | As planned. Independent of the builder. |
| Accessibility fixes (13 items) | Sonnet | Planned as Sonnet review + Haiku fixes. Moved to Sonnet because the fixes included focus logic, not just mechanical edits. |
| Deep-link collision fix, dialog fix | Opus (main session) | Small, but needed judgment |

## 5. New facts and flags since Phase 0

At 02:00 IST Claude pushed `w/claude/core` (PR #5). It changes things that matter for Sachi's tasks. **Update, 20 Dec: PR #5 is now merged into `main`, so the facts below are on `main`.** F20 is open: the mock has only the collapsed "How this was decided", not a Strands trace panel.

| # | Fact on `w/claude/core` | Effect | Suggested action |
|---|---|---|---|
| F20 | T11 row now reads "…recipe with history and play button, **Strands trace panel**; accessibility", due **06:30**, model sonnet | T11 scope may grow. The mock has only the collapsed "How this was decided". | Sachi decides: add a trace-panel design to the mock now (about 30 min, Sonnet), or wait for the merge |
| F21 | `TEAM.md` is rewritten, including the T11 row | A local status edit on that row would block `git pull` after the merge | Done: Sachi's local `TEAM.md` edit was restored. PR #5 is now merged; the T11 status is still unchanged (Sachi's decision, not in this push). |
| F22 | `PLAN.md` adds "T11 Screens wired to the WebSocket events (continued) · Sachi · after T04" | Sachi would edit Claude's `web/index.html` and `web/app.js`. That conflicts with "do not modify teammates' implementation files". | Ask Mridul: does Sachi wire screens in `web/`, or hand the spec to Claude? |
| F23 | Claude's real UI exists: `web/index.html`, `app.js`, `style.css`, `pcm-worklet.js` | Its IDs differ from `screens.md` § 7 (e.g. `btn-start`, `listen-state`, `question`, `live-card`, `trace-box`) | `screens.md` IDs stay proposals; T04 keeps its own. A mapping can be added on request. |
| F24 | Claude's UI marks 5 elements as live regions (`listen-state`, `notice`, `caption`, `question`, plus alerts). `caption` shows partial text. | Partial captions and state changes may be announced repeatedly. This is what `screens.md` § 6 avoids. | Handoff note to Claude (below). Sachi does not edit `web/`. |
| F25 | Claude's consent preselects "Nahi, sirf text" and mode "Type lines" | Differs from the spec default (no preselection, Q4) | Part of Q4 for Mridul |
| F26 | Demo laptop is Mridul's (D-023); the 12 clips come from `references/contracts/cases.json` | Answers Phase 0 Q3/Q4 once merged | Log in the Phase 0 answer log after the merge |

**Handoff note for Claude (T04), to send with the 06:00 check-in:**
> The T11 spec (`docs/design/screens.md` § 6) uses exactly two live regions: polite for committed changes, `role="alert"` for mic lost. In `web/index.html` on `w/claude/core`, `#listen-state`, `#notice`, `#caption` and `#question` are each live regions. `#caption` will read every partial. Suggest: drop `aria-live` from `#caption` and `#question`, drop `role="status"` from `#listen-state` and `#notice`, and route committed changes through one polite region. The mock in `web/mock/` shows the pattern, with 26 scripted checks passing.

## 5a. Visual pass (02:20–02:45 IST, at Sachi's request)

After Sachi's manual check ("works, but looks basic"), the mock was restyled. Only the look changed: no state, copy key, ID or interaction.

- **Palette.** It builds on the maroon, carrot and ghee colours of the repo's `docs/design.html`. There are 22 colour tokens per theme. Contrast was computed before building: every pair meets AA in light and dark (lowest text 5.16:1, lowest control border 3.80:1).
- **Type.** A serif display face (Georgia, with Devanagari fallbacks) for headings and the dish name, and the system sans for body text. Timer, quantities and history use tabular numbers. No web fonts are downloaded.
- **Components.**
  - App bar with a wordmark, a slim mock banner, and a compact mock-controls panel styled as tooling.
  - Card layout, with large selectable consent cards.
  - A recording status panel with a live dot. The dot pulses only if the user allows motion, and has distinct shapes for paused, mic-lost and stopping.
  - Question card with an accent rule; "Last heard" shown as a speech bubble.
  - Numbered step timeline; status pills with a check icon for "Corrected".
  - A featured "How to tell it's ready" callout; Changes as a timeline; a tinted "Still unknown" card.
  - A full-width sticky Pause/Stop bar.
  - 25 decorative inline SVG icons, all `aria-hidden`.
- **Models.** Opus set the design brief and verified the palette; Sonnet built the CSS and markup; Opus verified and fixed the Home row layout at 360 px.

| Check after the pass | Result |
|---|---|
| Fingerprint: every `id`, `data-state`, `data-go`, `role`, `aria-*`, `lang`, `name`, `value`, `type`, `tabindex` | **265/265 identical, same order** |
| Visible text | **Identical** (4,364 characters) |
| `mock.js` | **Byte-identical** (SHA-256 unchanged) |
| `npx --yes html-validate web/mock/index.html` | **0 problems** |
| `node --check web/mock/mock.js` | **OK** |
| External loads (`url(`, `@import`, `http`) | **None** |
| Behaviour checks (headless Edge) | **26/26 pass** |
| Text contrast measured in the browser: every visible text node in 16 states, against its real composited background | **0 failures.** Lowest 6.10:1 light, 8.41:1 dark (needs 4.5:1) |
| Controls under 44 × 44 px, 16 states | **0** |
| Horizontal scroll at 360 px | **None** (`scrollWidth` 345) |

Test note: in headless `--dump-dom` mode, CSS transitions do not advance, so the first contrast audit read a button mid-transition (1.27:1). With reduced motion forced (no transitions) the same state measures 13.34:1. That is the button's real resting value.

## 5b. Immersive redesign v4 (at Sachi's request)

Sachi asked for a premium, immersive look with a language choice, a sidebar, 3D-style depth and motion. Only `web/mock/` changed: `index.html` and `mock.css` were rewritten, `ui.js` is new, and `mock.js` is byte-identical.

- **Language.** English / हिंदी cards on Home plus a sidebar switch; one language shows at a time. हिंदी was Roman-script Hinglish (approved copy) in v4; no Devanagari was invented. *(Later changed by Sachi's language decision: हिंदी now shows Hindi in Devanagari. See `phase-1-final-report.md` § 1.5.)*
- **Look.** "Ghee & Ember": deep maroon sidebar with a gold active bar, luminous peach heroes, carrot and ghee accents, layered shadows, a drifting warm background with floating ingredient drawings, a 3D halwa bowl.
- **Screens.** Welcome hero with language cards; consent as a floating decision card; a maroon voice panel with a ripple mic and waveform; ingredient tiles with numbered badges and a gold highlight on the corrected quantity; question card with a carrot-gold rule; recipe hero, ingredient tiles, numbered method timeline, cue callout, changes timeline.
- **Motion.** Screen entrance, staggered rise, pop-in of new steps, button sheen and press, card tilt on fine pointers only. All inside `prefers-reduced-motion: no-preference`; transform and opacity only.
- **Sidebar and settings** move between existing screens only. Settings holds only the language switch.

| Check after v4 | Result |
|---|---|
| Original 265 attributes (`id`, `data-*`, `role`, `aria-*`, `lang`, …) | **265/265 present, same order** (new elements add attributes around them) |
| Original visible words | **721/721 present, same order** (punctuation-only separators such as "·" ignored) |
| `mock.js` | **Byte-identical** (SHA-256 unchanged) |
| `html-validate` | **0 problems** |
| `node --check` on `mock.js` and `ui.js` | **OK** |
| External loads | **None** |
| Existing behaviour checks | **26/26 pass** |
| New UI checks: language switch and sync, single-language text kept, sidebar nav and `aria-current`, focus on navigation, collapse, mobile drawer (open, focus, inert, Escape, focus return), testing drawer position, no scroll at 360 px | **32/32 pass** |
| Contrast, every visible text node in 19 states, at 360 and 1280 px, both languages, light and dark (8 runs) | **0 failures.** Lowest 5.27:1 light, 6.95:1 dark |
| Controls under 44 × 44 px | **0** in all 8 runs |
| Horizontal scroll at 360 px | **None** (`scrollWidth` 345) |

Fixed during review of the screenshots: live-card step numbers counted hidden steps (now count visible ones); the timer chip squeezed beside the mode note on phones (now stacked); the consent card background did not stretch; the testing tab covered content edges on laptops; the testing strip covered the top of the mobile drawer.

Not verified: a real screen reader, a real phone, Safari. Headless Edge only.

**Follow-up (Sachi: "you have removed states S0 to S9").** A state-by-state comparison of the pre-redesign mock and v4 (all 27 states, both languages) found every product element and line of text still present. But on laptops v4 had collapsed the testing controls into a closed vertical tab on the right edge, so the S0–S9 list was out of sight. Fixed: the panel now opens by default at 1024 px and wider, its header reads "S0–S9 walkthrough and all 27 states", and the tester's open or closed choice is remembered. On phones it stays a closed strip at the top, as before. The other differences the comparison showed are intended: the "·" and "/" between Hinglish and English (only one language shows now), and some English-only lines that now have a Hinglish version. Checks re-run: 26/26 behaviour, 32/32 UI, 0 contrast failures, validator 0, `mock.js` unchanged.

**Follow-up 2 (Sachi: attach the testing controls to the sidebar).** The testing panel now sits inside the left sidebar, below Settings, as a grey "Testing only" card (sidebar widened from 272 to 296 px). No right-hand panel any more. Current state and Previous/Next stay pinned while the list scrolls; on the collapsed rail the card is one icon that expands the sidebar; on phones it is in the menu drawer and a state jump closes the drawer. All 265 original attributes are present; the only reorder is the testing block itself, which now follows the sidebar navigation (its 61 attributes and the other 204 each keep their order). Checks: 26/26 behaviour, 41/41 UI (9 new for the docked card), contrast audit now including the testing card: 0 failures and 0 small targets in 8 runs, validator 0, `mock.js` unchanged.

## 6. Phase 1 exit checklist

- [x] Screen-state spec (`docs/design/screens.md`)
- [x] Copy list, every key defined (`docs/design/copy.md`)
- [x] Static mock with all 5 screens and the demo states (`web/mock/`)
- [x] "Mock data" banner on every screen, not dismissible
- [x] Validator clean, script syntax OK, no external loads
- [x] 44 px targets, visible focus, state in words, labels on all controls (code review + accessibility review)
- [x] 360 px reflow (screenshots + `scrollWidth`)
- [x] Contrast AA, light and dark (computed)
- [x] Scripted behaviour checks 26/26
- [ ] Keyboard walk-through by a person (Sachi, about 10 min: Tab through S0 → S9)
- [ ] Mridul's review at the 06:00 check-in (the T11 "done when" gate)
- [x] Q-C1 decided by Sachi: हिंदी mode is Hindi in Devanagari (final report § 1.5); Mridul's review and a native reader's check pending
- [ ] Copy questions Q-C2–Q-C5 and spec questions Q1–Q5, Q7, Q11, Q12 answered
- [ ] PR #5 is merged. Sachi shares this work on `sachi/my-tasks` for review; the T11 row in `TEAM.md` is not changed in this push
