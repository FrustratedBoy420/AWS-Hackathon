# Phase 1 final report · T11 Screens and copy (Sachi)

Date: 20 Dec 2026 · Branch: `sachi/my-tasks` · Base: `main` at `d15efff` (`main` has since moved on; PR #5 is merged)
**Not merged into `main`; Mridul merges. Phase 2 has not started.**

**Update after Sachi's review:** two open items were worked on after the first version of this report: the Hindi/Devanagari gap (§ 1.3) and checking motion visually with it switched on (§ 4.6). Sections 2, 6, 7, 8 and 9 are updated to match.

**Update 2, language decision:** Sachi decided that हिंदी mode shows Hindi in Devanagari. It is implemented in the mock and tested (§ 1.5, § 4.7). This changes `web/mock/` including `mock.js`, which was byte-identical until now. These changes are **not committed or pushed**; the last push (`224dd37`) has the Hinglish version.

Decisions needed before any further implementation are in `docs/sachi/phase-1-decisions.md`.

This report closes Phase 1. The detailed working log (review findings, model use, flags F20–F26 from PR #5, each redesign pass) stays in `docs/sachi/phase-1-t11-report.md`. Every result below comes from a fresh run of all checks made just before this report was written.

---

## 1. Work completed

### 1.1 Phase 1 tasks (plan § 4, T11)

| Task | Result |
|---|---|
| Screen-state spec | `docs/design/screens.md`: 5 screens (Home, Consent, Recording, Question card, Recipe), every state, element IDs, `data-state` values, the S0–S9 walkthrough of the repo's 7-line demo, edge and error states, accessibility mapped to the `AGENTS.md` gate, handoff to T04/T10, design defaults D-S1–D-S7, open questions |
| Copy list | `docs/design/copy.md`: every visible string by key, in Hinglish and English (86 original keys, plus 13 proposed rows for the redesign), copy rules, unit display rules, screen-reader texts, open copy questions Q-C1–Q-C5 |
| Static clickable mock | `web/mock/`: all screens, 27 states, deep links `index.html#state=<name>`, a testing panel to jump to any state. Runs from `file://` with no server, install or network |
| Review and fixes | Lead review of the spec and an independent accessibility review: 12 findings (plus 3 from screenshots and the validator), all fixed. Examples: two live regions only, delete-dialog bug, focus after Skip/Confirm/Stop, sticky bar covering focus |
| Phase 0 defaults applied | Repo's 7-line demo; mock in `web/mock/`; consent "Save voice clips: yes / text only" with neither preselected |

### 1.2 UI redesign passes (at Sachi's request)

| Pass | What changed |
|---|---|
| 1. Visual pass | Maroon/carrot/ghee palette, serif display type, cards, icons, timeline, sticky control bar |
| 2. v3 "premium" pass | Grouped, visually secondary testing panel; better buttons and cards; S0–S9 consistent; container-query layouts |
| 3. v4 immersive redesign | Language choice (one language at a time), sidebar navigation, "Ghee & Ember" palette with depth, 3D-style cards and motion, every screen redesigned (§ 3) |
| 4. Fix: "S0–S9 removed" | A state-by-state comparison found all product content present, but on laptops the testing panel had become a closed tab on the right edge. It now opens by default and says "S0–S9 walkthrough and all 27 states" |
| 5. Testing panel docked in the sidebar | The testing panel moved from the right into the left sidebar as a grey "Testing only" card; Current state and Previous/Next stay pinned while scrolling |

### 1.3 Follow-up: Hindi (Devanagari) gap analysis and draft copy

**Finding.** The "हिंदी" mode shows Hinglish in Roman script, not Devanagari. Every text shown in हिंदी mode was collected across all 27 states, the question outcomes and the playing state:

| Group | Count | Shown today in हिंदी mode |
|---|---|---|
| Interface copy that has a Hinglish version | 69 strings | Hinglish, Roman script |
| Product copy with **no Hindi version at all** | 41 strings (21 on screen, 20 announcements seen) | English |
| Screen-reader announcements | 22 message types | Always English |
| The cook's own words (dish, ingredients, 7 spoken lines) | 15 strings | Roman script, as recognised |
| Testing controls | 74 strings | English, by design (not product) |
| Already in Devanagari | 2 ("हिंदी", "अ") | — |

**Prepared.** `docs/design/copy-hi-devanagari.md` (new, draft). It contains:
- a Devanagari version of every product string, keyed to `copy.md`, beside the current Hinglish and the unchanged English;
- the gap analysis and the writing rules used;
- the cook's spoken lines as reference-only transliteration;
- 6 decisions for Mridul (D1–D6) and the steps to wire it in later.

**Gaps found in the existing Hinglish** (flagged, not edited):
- `consent.retention`: the Hinglish leaves out "It is not encrypted automatically", a privacy fact. The Devanagari draft includes it (linked to Q-C4).
- `consent.clips_yes`: the Hinglish drops "so family can hear your own words". An optional fuller Devanagari form is given.
- `rec.pause` / `rec.resume` use the informal "Roko" / "Phir se suno"; the draft uses polite forms. Mridul to choose.

**Not done at that time, on purpose** (now superseded by § 1.5). The Devanagari was **not wired into the mock**. That needs:
- Mridul's decision (Q-C1);
- a check by a native Hindi reader;
- a change to `mock.js`, which holds the status lines, questions and all announcements, and must stay unchanged in Phase 1.

English and Hinglish copy were not changed; `copy.md` only gained a one-line pointer under Q-C1.

### 1.4 Follow-up: motion checked visually, with motion on

All earlier tests ran with reduced motion forced. This time headless Edge was driven in real time over the DevTools protocol with motion **on**, to sample animations mid-flight, hover and press with a simulated mouse, resize live, and capture frame sequences. **31/31 checks pass** (§ 4.6). No defect was found and **no code was changed**.

### 1.5 Language decision implemented: हिंदी mode is Hindi in Devanagari

**Decision (Sachi, 20 Dec 2026):** the हिंदी option uses proper Hindi in Devanagari script instead of Roman-script Hinglish. English mode stays as it was. The cook's own words stay exactly as spoken. Reference copy: `docs/design/copy-hi-devanagari.md`, with its defaults D3 (quotes verbatim), D4 (encryption sentence included), D5 (polite रोकें / फिर से सुनें) and D6 (सामग्री). D2 is now "replace Hinglish", not "three choices". This supersedes the "not wired in" status in § 1.3.

**What changed** (`web/mock/` only, uncommitted):

| File | Change |
|---|---|
| `index.html` | 70 Hinglish spans now Devanagari (`lang="hi"`); 21 English-only product strings got a Hindi pair (skip link, sidebar Saved recipes / Recipe / Settings, mode banner on both screens, Saved heading, "Saved · date", "Sample" ×3, Delete, cue state, mock audio note, Still unknown ×3, How this was decided ×2, sample note); English glosses "(carrots)", "(milk)" hidden in Hindi mode; `<html lang>` default `hi`; testing card, brand and the "English" button marked `lang="en"`. **No ID, `data-go`, structure or English text changed**, except one line below |
| `mock.js` | Hindi half of every text pair is Devanagari (`MILK_Q`, `STATUS`, `Q`, `CHOICES`, catching-up, Pause/Resume). Announcements are now `[Hindi, English]` pairs: `announce()` speaks the language on screen and sets `lang` on the live region. The recipe's clip-state line uses the two-span pattern instead of English-only text. **States, timings, interactions and every English string unchanged**; the 15 removed literals are all Hinglish. New SHA-256 `0579b118…7521` (was `d809f68c…ac4`) |
| `ui.js` | Sets `<html lang>` to `hi`/`en`; accessible names in the chosen language (collapse/expand sidebar, open/close menu, delete, "Main" nav) |
| `mock.css` | `.en-only` glosses hidden in Hindi mode; no negative letter-spacing on Devanagari (it breaks the headline join); line-height 1.32 for Devanagari in large headings. English-mode rules unchanged |

**The one English-mode text change:** the हिंदी card's English description "In Roman script (Hinglish)" is now "In Devanagari script". The old line would be false after this decision.

**Kept as is, on purpose:** the cook's words (dish name "Gajar ka halwa", ingredient words ghee/gajar/doodh/chamach/bhuno, the 7 spoken lines, the quotes) stay in Roman script as recognised; "Miraaz" and "Strands" stay Latin (brand names); digits stay Western; the testing card stays English (testing tool, not product). Announcements and the "How this was decided" lines use Hindi words (घी, गाजर, दूध, चम्मच) because they are interface sentences, as the English versions use "milk" and "carrots"; the recipe card itself keeps the recognised words.

**Results** (all fresh runs on the changed mock; details in § 4.7):
- New two-language test, all 27 states plus 9 interactions, old vs new: **9/9 pass.** Hindi mode shows **0** Latin-script interface strings outside the cook's words, brand names and testing card (was **107** before); all **32** announcements are Devanagari with `lang="hi"`; all accessible names are Hindi. English mode: text, announcements and accessible names are **identical** to the committed mock except the one card line above.
- Behaviour **26/26**; UI **41/41** (one expectation updated from "Ghar" to "घर"); contrast **0 failures, 0 small targets** in all 8 runs (360/1280 × hi/en × light/dark), no sideways scroll; html-validate 0; IDs 98/98 same order; 27/27 states.
- Motion (real time): **30/31 or 31/31** per run; see § 4.7 for the one flaky sample.

**Missing or incomplete translations:** none in the product UI. Not translated by design: testing card (74 strings), cook's words (15), brand names. **New Hindi not in the draft** (needs the native check like the rest): "जवाब नोट किया गया (मॉक: कोई बदलाव नहीं किया गया)" (mock-only announcement), the six accessible names, "In Devanagari script" (English), and the fuller consent lines "हाँ, क्लिप सेव करें, ताकि परिवार आपके अपने शब्द सुन सके" and "सिर्फ़ टेक्स्ट: रेसिपी रहेगी, क्लिप सेव नहीं होंगी" (chosen so the Hindi says what the English says).

---

## 2. Files created and modified

The files below were committed and pushed by Sachi in `224dd37` on `sachi/my-tasks`. The Devanagari change (§ 1.5) modifies the four `web/mock/` code files, `README.md` and the docs marked below; those changes are **uncommitted**. No teammate file was touched: `TEAM.md`, `web/index.html`, `web/app.js` and `server/` have no difference from `origin/main` (as last fetched).

| Path | Purpose | Size |
|---|---|---|
| `docs/SACHI-IMPLEMENTATION-PLAN.md` | Sachi's plan for T11, T14, T15, T18 (T17 on hold): phases, model allocation, status | 320 lines |
| `docs/sachi/phase-0-alignment.md` | Phase 0: ownership check, open questions to the team, defaults used while answers are pending | 109 lines |
| `docs/sachi/phase-1-t11-report.md` | Detailed Phase 1 working log: checks, review findings, model use, flags F20–F26, each redesign pass | 165 lines |
| `docs/sachi/phase-1-final-report.md` | This report | — |
| `docs/design/screens.md` | Screen-state spec (T11 deliverable). § 8b covers the language mode, sidebar and testing card | 308 lines |
| `docs/design/copy.md` | Copy list (T11 deliverable). Includes the proposed keys for the redesign; the Recipe table's column order was fixed to "Hinglish \| English" like the others; Q-C1 now points to the Devanagari draft (English and Hinglish text unchanged) | 195 lines |
| `docs/design/copy-hi-devanagari.md` | Devanagari copy for every product string, keyed to `copy.md`; gap analysis; decisions D1–D6. **Adopted and wired into the mock (§ 1.5)**; native check pending | — |
| `web/mock/index.html` | Mock markup: sidebar, testing card, 4 screens + question card, two live regions. Hindi text in Devanagari (§ 1.5) | 315 lines |
| `web/mock/mock.css` | Visual system: colour tokens (light and dark), layout, motion behind `prefers-reduced-motion`. Devanagari spacing rules (§ 1.5) | 655 lines |
| `web/mock/mock.js` | State machine: 27 states, interactions, deep links, announcements. Unchanged from the dialog fix in the first build until § 1.5, which changed only its text: Hindi strings in Devanagari and announcements in the chosen language | 286 lines |
| `web/mock/ui.js` | Presentation only: language choice (and page language and accessible names since § 1.5), sidebar collapse and mobile drawer, active nav item, testing card behaviour, tilt. Never changes mock states itself | 153 lines |
| `web/mock/README.md` | How to open and use the mock, what it is and is not | 40 lines |

Test harnesses (`behaviour.html`, `ui-test.html`, `audit5.html`, `compare.html`, `harvest.html`, `motion/motion.mjs`, `audit-motion.html`) and screenshots are kept locally, **not in the repo**. The motion follow-up (§ 1.4) changed no file in `web/mock/`; the language decision (§ 1.5) did.

---

## 3. UI/UX improvements

| Area | What was built |
|---|---|
| **Language selection** | Two cards on the welcome screen (English, हिंदी) and a switch under Settings in the sidebar. All four stay in sync (`aria-pressed`), the choice is remembered, and only one language shows at a time. Text that exists in one language only always shows. Default: हिंदी (D-S7). **हिंदी shows the approved Hinglish copy in Roman script**, and the card says so ("Roman lipi mein (Hinglish)") |
| **Sidebar** | Deep maroon, logo and brand, Home, Record a recipe (highlighted), Saved recipes, Recipe, Settings (language only). The active item follows the visible screen (`aria-current`). Collapses to an icon rail on laptops; becomes a menu drawer on phones (backdrop, Escape, page behind made `inert`, focus returns to the menu button). Moves only between existing screens: no new product features |
| **Testing controls** | Grey, off-brand card docked at the bottom of the sidebar, labelled "Testing only" and "Mock state controls (design mock only, not part of the product)", with its own landmark. S0–S9 walkthrough plus every edge state in groups. Current state and Previous/Next stay pinned while scrolling. Collapsed rail: one icon that expands the sidebar. Phones: inside the drawer; a state jump closes it |
| **3D effects** | Layered cards with soft depth shadows; a 3D halwa bowl illustration; cards tilt slightly towards the pointer with a light glare (mouse only, never with reduced motion) |
| **Animations** | Screen entrance; staggered rise of cards; pop-in of new recipe steps and tags; gold glow on the corrected quantity; breathing mic with ripples and an animated waveform while listening; button sheen, hover lift and press; slowly drifting background with floating ingredient drawings. All inside `prefers-reduced-motion: no-preference`. The looping animations move only transform and opacity, except the bowl's steam lines (a small SVG repaint); the one-off gold glow animates a shadow. Checked with motion on in § 4.6 |
| **Colours** | "Ghee & Ember": deep maroon, warm cream, carrot orange, ghee gold, with gradients and highlights. Every text/background pair was computed for WCAG AA before building, then measured in the browser (§ 4) |
| **Screens** | Welcome hero with language cards; consent as a floating decision card; maroon voice panel; ingredient tiles with numbered badges; question card with a carrot-gold rule; recipe hero, ingredient tiles, numbered method timeline, "How to tell it's ready" callout, changes timeline, "Still unknown" card |
| **Responsiveness** | Layouts respond to the width of the content area (container queries), so they adapt when the sidebar collapses. Works from 360 px with no sideways scroll; dock is not sticky on screens under 480 px high |
| **Themes** | Light and dark follow the system setting; both have their own verified palette |

---

## 4. Testing results (fresh run, headless Microsoft Edge)

### 4.1 Static checks

| Check | Result |
|---|---|
| `npx --yes html-validate web/mock/index.html` | **0 problems** |
| `node --check` on `mock.js` and `ui.js` | **OK** |
| External loads (`http`, `url(`, `@import`, `fetch(`, `XMLHttpRequest`, `WebSocket`, `getUserMedia`) | **None** |
| Live regions | **Exactly 2** (`#live-region` polite, `#live-alert`) |

### 4.2 Behaviour checks: 26/26 pass

Delete dialog (opens, default focus on "Keep it", Yes deletes, Keep after an earlier Yes keeps, Escape keeps, focus returns to Delete); consent (Start disabled until a choice, hint shown and hidden); question (shown at S7, Skip focus, Confirm focus, cue tag); S6 ghee 2½ with carrots unchanged; Stop (stopping state, focus, recipe shown); incomplete recipe shows "Needs confirmation"; exactly two live regions; deep-link format; no sideways scroll at 360 px.

### 4.3 UI checks: 41/41 pass

| Group | Checks |
|---|---|
| Language (8) | Default हिंदी; Hinglish shown and English hidden; single-language legend; switch to English; English shown and Hinglish hidden; all 4 language buttons in sync; single-language text never hidden; sidebar switch back |
| Sidebar navigation (6) | Home active on S0; Recipe opens S9; Recipe becomes active; focus moves to the recipe heading; Record opens consent; Saved recipes goes Home |
| Collapse (5) | Sidebar narrows (296 → 88 px); `aria-expanded` false; nav keeps accessible text; expands again; drawer buttons hidden on laptop |
| Testing card (9) | Inside the sidebar; open by default; within the sidebar width; no overlay on the right; S0–S9 all present; S5 button works; Next state works; list hidden when collapsed; card icon expands the sidebar |
| Mobile drawer (13) | Sidebar hidden; menu button visible; drawer opens; focus moves into it; page behind inert; `aria-expanded` true; Escape closes; focus back on menu; inert removed; nav closes drawer and opens recipe; testing S7 closes drawer and shows S7; focus never left in the hidden drawer; no sideways scroll |

### 4.4 Accessibility and contrast audit

Every visible text node in 19 states measured against its real composited background, plus every control's size. Testing card included at 1280 px (at 360 px it is inside the closed drawer). These runs used reduced motion for stable readings; two more runs with motion **on**, taken after the animations settle, are in § 4.6.

| Run | Text nodes | Lowest contrast | Contrast failures | Controls < 44 × 44 px | `scrollWidth` |
|---|---|---|---|---|---|
| 360 px · हिंदी · light | 472 | 5.27:1 | **0** | **0** | 345 |
| 360 px · English · light | 474 | 5.27:1 | **0** | **0** | 345 |
| 360 px · हिंदी · dark | 472 | 6.95:1 | **0** | **0** | 345 |
| 360 px · English · dark | 474 | 6.95:1 | **0** | **0** | 345 |
| 1280 px · हिंदी · light | 1,555 | 5.27:1 | **0** | **0** | 1265 |
| 1280 px · English · light | 1,557 | 5.27:1 | **0** | **0** | 1265 |
| 1280 px · हिंदी · dark | 1,555 | 6.95:1 | **0** | **0** | 1265 |
| 1280 px · English · dark | 1,557 | 6.95:1 | **0** | **0** | 1265 |

AA needs 4.5:1 for body text. Other gate items in place: visible 3 px focus ring (and a light ring on dark surfaces), state always in words (not colour alone), labels on all controls, `lang="hi"` on Hindi (Devanagari) text and `lang="hi-Latn"` on the cook's Roman-script words, skip link, `scroll-padding-bottom` so the dock never hides focus.

### 4.5 Mobile checks

No sideways scroll at 360 px in any state, language or theme; 0 small targets on mobile; drawer behaviour covered by 13 UI checks (§ 4.3); screenshots at 360 px in light and dark (§ 6). With motion on, there is also no sideways scroll while the entrance and floating items animate (§ 4.6).

### 4.6 Motion checks with motion ON (follow-up): 31/31 pass

Method: headless Edge driven in real time over the DevTools protocol (`motion/motion.mjs`), `prefers-reduced-motion: no-preference`, simulated mouse for hover and press, live viewport resizing, frames captured mid-animation. No virtual time, so animations ran at real speed.

| Area | What was checked | Measured result |
|---|---|---|
| Entrance (Home) | Content starts hidden and rises in; fully visible when done; nothing left semi-transparent | Opacity 0 at 40 ms → 1 by 1.8 s for heading, language cards, button, bowl, saved row; 0 elements below opacity 1 after settling |
| Ambient motion | Drift, float, bob, steam running; what each animates | All 4 running; 12 looping animations on Home. 11 animate only transform/opacity; the steam lines animate `stroke-dashoffset` (a small SVG repaint) |
| Primary button | Hover lift, sheen, press feedback | Lifts 2 px; sheen sweeps across; press scales to 0.98 |
| Language card | Tilt towards the pointer, glare, return to flat | Tilts (rotateX 1.5°, rotateY 2.45°); glare opacity 1; flat again after the pointer leaves |
| Sidebar item | Hover background, icon nudge | Background highlights; icon moves 2 px and scales 1.06 |
| Consent option | Hover lift/tilt | Transform changes on hover |
| Screen transition | Home → Consent fades and slides; ends clean | Opacity 0.25 and 10 px offset at 30 ms → opacity 1, no transform at 900 ms |
| Listening | Waveform moves; mic breathes and ripples | Bar heights differ frame to frame; 20 bar animations, breathing and 2 ripples running |
| Paused | Motion stops | 0 bar animations; dot becomes a still ring |
| Correction (S6) | "Corrected" tag pops in; quantity glows and settles | Tag opacity 0 → 1; gold glow 0.83 → 0.56 → 0.22 → none |
| Sidebar collapse | Width animates | 296 → 218 → 111 → 89 → 88 px |
| Live resize (recipe) | 1366 → 1024 → 820 → 600 → 360 px | No sideways scroll at any width; two columns → one; sidebar becomes a drawer below 900 px |
| Mobile drawer | Slides in from the left | left −196 → −26 → −2 → 0 px |
| Frame rate | Busiest screen (listening) | 60 fps in headless software rendering (not a real-device figure) |
| Reduced motion | Everything still when the user asks for it | 0 animations, 0 s transitions, no tilt |
| Contrast with motion on | Audit after animations settle (1.6 s per state) | 0 failures, 0 small targets at 360 px (हिंदी) and 1280 px (English); lowest 5.27:1 |

**Observations (no change made):**
- On Home, the staggered entrance takes about 1 s before everything is in place, and every screen change replays it. That is fine for a demo; for heavy daily use it could be shortened (for example to 0.4 s). That is a design choice for Sachi.
- Tilt and hover effects only apply with a mouse; touch phones get the press feedback and transitions, not tilt. This is intended.

### 4.7 Language checks after the Devanagari change (two-language test)

Harness `lang-test.html` + `lang-check.py` (local): loads the committed mock and the changed mock, runs all 27 states plus 9 interactions (skip, confirm, two answer choices, play, delete, stop with nothing recorded, pause, resume) in both languages, and records visible text, announcements, live-region `lang`, accessible names and page `lang`.

| Check | Result |
|---|---|
| Hindi: Latin-script interface text outside cook's words, brand names and testing card | **0** (committed mock: 107) |
| Hindi: page `lang="hi"` in every state | **Pass** |
| Hindi: announcements in Devanagari with `lang="hi"` | **32/32** |
| Hindi: accessible names in Hindi (brand "Miraaz" and testing card excepted) | **Pass** |
| English: visible text, announcements, accessible names vs committed mock | **Identical** except "In Roman script (Hinglish)" → "In Devanagari script" (5 Home snapshots) |
| English: page `lang="en"`; announcements English; no Devanagari except the name हिंदी and the अ glyph | **Pass** |

**Existing suites:** behaviour 26/26 (motion on and off). UI 41/41 with reduced motion; one expectation changed ("Ghar" → "घर"), the old file kept as `ui-test-hinglish-era.html`. With motion on, the simulated clock in headless Edge no longer finishes CSS transitions reliably: three collapse/drawer checks fail on the **committed copy as well** (37–39/41 on both), so they are a harness limit, not a regression; the real-time motion test confirms collapse 296 → 88 px and the drawer slide-in.

**Motion (real time):** 31/31 in one run, 30/31 in two. The failing check is the first entrance sample: it is read 70 ms after `Page.reload` is sent, without waiting for the new page, so it sometimes reads the settled old page. The committed copy also produced an implausible profile in its run. The animation CSS is byte-identical to the committed version, and all other 30 checks passed in every run.

**Contrast and targets:** 8 runs, 0 failures, 0 targets under 44 px, lowest 5.27:1 light and 6.95:1 dark (unchanged), scrollWidth 345 at 360 px.

**Screenshots** (local, `shots-dv/`): Hindi at 1280 px (Home, consent, question, incomplete recipe, mic lost, delete dialog, dark "ढाई या दही" question) and at 360 px in light and dark (Home, consent denied, S6, recipe, mic lost). 360 px shots were taken inside a 360 px frame: a 360 px headless window crops the page on the old and new copies alike.

---

## 5. Functionality preservation

| Item | Evidence | Status |
|---|---|---|
| `mock.js` | Byte-identical (SHA-256 `d809f68c…ac4`) through all redesign passes. Since the language decision (§ 1.5), text changes only: new SHA-256 `0579b11866504cc63f1500815077b60b3737e385aabf29685ddeff0087797521`. Same 27 state functions; every English string still present; behaviour 26/26 | **Text changed; behaviour unchanged** |
| Original element IDs and attributes (`id`, `data-state`, `data-go`, `data-mode`, `role`, `aria-*`, `lang`, `name`, `value`, `type`, `tabindex`) | Compared with the fingerprint taken before the redesigns | **265/265 present.** The only reorder is the testing block moving into the sidebar; its 61 attributes and the other 204 each keep their original order |
| State names | `data-go` values | **All 27 present and reachable**: S0–S9, home-empty, home-delete, consent-denied, rec-paused, rec-catching-up, rec-agent-pending, rec-gap, rec-mic-lost, rec-stopping, rec-stop-incomplete, q-confirm, q-ambiguous-target, q-ambiguous-dahi, recipe-clips, recipe-text-only, recipe-unavailable, recipe-incomplete |
| Visible copy | Words of the original mock | **721/721 present** |
| Screen content per state | Old mock vs current, all 27 states, both languages | **Nothing missing.** Intended differences only: the "·" and "/" that joined Hinglish and English (one language shows now), and some English-only lines that now also have Hinglish |
| Interactions | 26 behaviour checks | **All pass** |
| Deep links | `index.html#state=<name>` | **Unchanged** |

---

## 6. Screenshots

Screenshots are kept locally on Sachi's laptop in a temporary folder, **not in git**. File names are listed for reference and can be shared on request.

**Current layout (testing card docked in the sidebar):** `shots2/` (local)
- `A1-home-sidebar-top.png`: welcome screen in हिंदी, sidebar, Settings, testing card
- `A2-listening-card-scrolled.png`: S5 listening, sidebar scrolled, pinned Current and Previous/Next
- `A3-recipe-tall.png`: S9 recipe, full height
- `A4-collapsed-rail.png`: S7 question with the collapsed sidebar and testing icon
- `A5-dark-scrolled.png`: S6 in dark theme, हिंदी
- `A6-mobile.png`: phone: page, menu drawer, drawer scrolled to the testing card

**v4 product screens, taken before the testing panel was docked** (screens are current; the testing panel appears on the right or as a top strip, and the sidebar is 24 px narrower): `shots/` (local)
- `L1-welcome-hindi.png`, `L2-welcome-english.png`, `L3-consent.png`, `L4-listening.png`, `L5-carrots.png`, `L6-question.png`, `L7-recipe.png`, `L8-testing-open.png`
- `D1-welcome-dark.png`, `D2-listening-dark.png`, `D3-recipe-dark.png`
- `M1-mobile-light.png`, `M2-mobile-dark.png`, `M3-mobile-drawer-testing.png`

**Motion frames and contact sheets (follow-up, motion on):** `motion/` (local)
- Contact sheets: `sheet-entrance.png`, `sheet-transition.png`, `sheet-hovers.png`, `sheet-listening.png`, `sheet-correction.png`, `sheet-drawer.png`, `sheet-resize.png`
- 34 individual frames in `frames\` (`01-entrance-*`, `02-hover-button`, `03-hover-language-card-tilt`, `04-hover-sidebar-item`, `05-transition-consent-*`, `06-hover-consent-choice`, `07-listening-frame-*`, `08-paused-still`, `09-correction-*`, `10-collapsed-recipe`, `11-resize-recipe-*`, `12-mobile-drawer-*`)
- Numbers behind § 4.6: `motion-report.json`

**Earlier passes (superseded, for comparison only):**
- v3: `v3/` (local) (`laptop-S0/S1/S2/S5/S9.png`, `laptop-panel.png`, `mobile-light.png`, `mobile-dark.png`, `mobile-panel.png`)
- Visual pass 1: `visual-pass/` (local) (`home.png`, `light-a.png`, `light-b.png`, `dark-a.png`)
- First build: `mock-shots/` (local) (12 files)

---

## 7. Pending items

| # | Item | Owner | Why it matters |
|---|---|---|---|
| P1 | **Keyboard walk-through by a person**: Tab through S0 → S9, the sidebar, the drawer and the testing card (about 10 min) | Sachi | Focus was checked by script only |
| P2 | **Mridul's review** of `screens.md`, `copy.md` and the mock | Mridul | It is the T11 "done when" gate |
| P3 | Review the **13 proposed copy rows** for the redesign (language cards, sidebar labels, Settings) | Mridul | New copy, not yet approved |
| P4 | Answer **Q-C1–Q-C5** (copy) and confirm **D-S1–D-S7** (design defaults, including हिंदी as default) | Mridul | Defaults are in use until answered |
| P5 | **Native Hindi reader's check** of the Devanagari now shown in the mock, including the new lines listed in § 1.5 | Native reader | Sachi decided Devanagari (§ 1.5); the wording is Claude's and unchecked |
| P5a | **Mridul's review** of the language decision and the Devanagari copy (copy approval is his, per the T11 gate) | Mridul | Done in the mock (§ 1.5); not reviewed |
| P5b | **Commit and push** the Devanagari change (4 mock files, README, docs) | Sachi | Uncommitted; needs Sachi's approval. The Hinglish gaps no longer show: Hinglish is not displayed, and the Devanagari includes the encryption sentence, the fuller clips line and polite Pause/Resume |
| P6 | Decide on the **sidebar** for the real UI, and add a guard against leaving a recording from it | Mridul / Claude (T04) | Design proposal only; the real UI's IDs differ (F23) |
| P7 | **PR #5 (now merged) flags F20–F26**: T11 on `main` includes a Strands trace panel, which the mock does not have yet (F20); Sachi wires screens to WebSocket events after T04 (F22); five live regions in Claude's UI (F24); preselected consent (F25) | Sachi → Mridul | Now on `main`; trace-panel gap and wiring scope need a decision |
| P8 | Send the **live-regions handoff note** to Claude (text in `phase-1-t11-report.md` § 5) | Sachi | Not sent yet |
| P9 | Set the T11 row in `TEAM.md` | Sachi | PR #5 is merged, so this is now possible; not part of this push (Sachi's decision) |
| P10 | Confirm the Phase 0 defaults (demo script, mock location, consent default) and log the answers | Team | Pending in `phase-0-alignment.md` |
| P11 | PR from `sachi/my-tasks` for Mridul | Sachi | Phase 0–1 work pushed in `224dd37`; the Devanagari change is not yet in it (P5b) |
| P12 | Keep screenshots and motion frames if wanted | Sachi | They are in a temporary folder |
| P13 | Optional: shorten the entrance animation (about 1 s on Home) | Sachi | Design choice; not a defect |

---

## 8. Limitations (not tested or not verified)

- **Browsers:** headless Microsoft Edge (Chromium) only. Not tested in Chrome, Firefox or Safari. Safari has no `:has()` before 15.4 and handles some layout differently.
- **Assistive technology:** no real screen reader (NVDA, Narrator, VoiceOver). Announcements now follow the chosen language; Hindi ones need a Hindi voice installed, which was not tested.
- **Devices:** no real phone or tablet, no touch input. Mobile was checked in a 360 px viewport only.
- **Motion:** now checked with motion on, in real time, in headless Edge with a simulated mouse (§ 4.6). Still not checked: a real GPU and screen (headless renders in software), real-device frame rate and battery use, a physical mouse or trackpad, and touch.
- **Contrast method:** measured against each element's solid background colour. The soft radial glows on top of the hero gradients were not composited; hero text was verified against the darker gradient end.
- **On phones**, the testing card was audited at 1280 px only, because it is hidden in the closed drawer at 360 px.
- **Not tested:** Windows High Contrast / forced colours, browser zoom at 200–400 % (360 px reflow approximates 400 % on a 1440 px screen), right-to-left, printing.
- **Dark theme** was triggered with Edge's forced dark mode flag, not a system setting change.
- **Saved preferences** (language, sidebar, testing card) use `localStorage`; on browsers that block it from `file://`, the mock still works but forgets the choices.
- **Devanagari:** written by Claude, not by a native Hindi speaker; not checked by one. On screen it was checked in headless Edge with Windows fonts (Nirmala UI) at 360 and 1280 px; other systems' Devanagari fonts were not tested.
- **Not the product:** no microphone, audio, speech recognition, agent or saved data. The play button and timer are sample-only, as the mock banner says.

---

## 9. Phase 1 completion status

| | Status |
|---|---|
| **Technically complete** | **Yes.** All Phase 1 deliverables exist (spec, copy list, mock, README, reports). All automated checks pass: validator 0, 26/26 behaviour, 41/41 UI, 31/31 motion (motion on), 0 contrast failures and 0 small targets in 8 + 2 audit runs, `mock.js` byte-identical, 265/265 original attributes, 27/27 states, 721/721 original words |
| **Follow-up items** | **Done:** Devanagari gap analysis and draft copy (§ 1.3); motion verified with motion on (§ 1.4, § 4.6); **हिंदी mode switched to Devanagari and tested (§ 1.5, § 4.7)**. **Pending:** native reader's check (P5), Mridul's review (P5a), commit and push of this change (P5b) |
| **Formally complete** | **No, pending approval:** |
| — Sachi's approval of Phase 1 | Pending (this report) |
| — Sachi's keyboard walk-through (P1) | Pending |
| — Mridul's review, the T11 "done when" gate (P2–P4) | Pending |
| — Devanagari: native reader's check, Mridul's review, commit (P5–P5b) | Implemented and tested; check, review and commit pending |
| — Commit and PR | Phase 0–1 pushed in `224dd37`. The Devanagari change is uncommitted; PR not opened |
| **Phase 2** | **Not started.** Waiting for approval |
