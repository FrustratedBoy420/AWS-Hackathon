# T11 review checklist: design mock, copy, accessibility, Devanagari

For Mridul's review of Sachi's T11 mock (`web/mock/`). Prepared 20 Dec 2026, 12:30 IST; updated 14:00 IST.

**Status:** Mridul approved the T11 review and decision D3 (relayed by Sachi, 20 Dec). No comments on individual rows R1–R10 were received, so the only corrections are D3 (§ 4). T11 is not done until the native-reader check and Sachi's keyboard walk-through (§ 5).

`TEAM.md` done-when for T11: "Mock in `web/` reviewed by Mridul; 44 px targets, visible focus". On `main` the row reads "review (PR #9, #13; owner and accessibility review open)". It also says "The separate design mock and human review remain with Sachi and Mridul."

## 1. How to open it

Open `web/mock/index.html` in a browser. It needs no server and no network.
- Jump to any of the 27 states with `#state=<name>`, or use the Testing card.
- Switch language with the top-bar switch or the language cards.
- Switch light or dark with the sun/moon button in the top bar. Until you choose, it follows the system setting.

## 2. Checks rerun after D3

Edge headless on Sachi's laptop, 20 Dec, after the D3 change (40 Hindi strings). Same results as the 12:00 run before D3.

| Check | Result |
|---|---|
| Language test: 27 states and 9 interactions, both languages | **9 / 9 pass.** Hindi mode: 0 Latin interface strings (107 before Devanagari); 32 / 32 announcements in Devanagari with `lang="hi"`; accessible names in Hindi. English mode identical to the committed mock except the Hindi card's description |
| Behaviour test | **26 / 26** |
| UI test (reduced motion) | **41 / 41** |
| Contrast and target audit: 360 and 1280 px, हिंदी and English, light and dark, reduced motion | **8 / 8 clean.** Lowest contrast 5.27 light, 6.95 dark; 0 targets under 44 px; no sideways scroll (scrollWidth 345 at 360, 1265 at 1280) |
| `html-validate`, `node --check` on `mock.js` and `ui.js` | OK |
| External requests | none |
| Devanagari consistency | **0** words spelled two ways (nukta, chandrabindu) |

**About motion.** With animation on, the headless audit samples text and buttons mid-transition. In English mode it then reports false contrast "fails" on the language cards (1.0–2.2) and 43.6 px buttons. With reduced motion, or after the animation settles, all checks are clean. The real-time motion test from Phase 1 (30–31 / 31) is unchanged: same CSS.

**Objective defects found in this review: none.** The only design change is D3, which is a vocabulary decision.

## 2a. Automated keyboard check (Phase 3, 20 Dec)

`docs/qa/mock-keyboard-check.mjs` presses real keys (Tab, Shift+Tab, Enter, Space, arrows, Escape) in headless Edge through the DevTools protocol. Run: `node docs/qa/mock-keyboard-check.mjs web/mock/index.html <scratch>/kbd.json`.

**Coverage.**
- All 27 states, in 3 runs: 1280 px हिंदी, 360 px हिंदी and 1280 px English (81 walks, 2,229 Tab stops).
- Six keyboard scenarios.
- Reduced motion on.

| Check | Result |
|---|---|
| Every focusable, visible control is reached by Tab; nothing hidden or off-screen is reached | **81 / 81 walks clean** |
| A visible focus indicator on every stop (3 px outline, or the choice card's outline for radio buttons); every stop matches `:focus-visible` | **pass**; outline contrast at least **5.46 : 1** (3 : 1 needed) |
| Every stop has an accessible name; none is inside `aria-hidden` | **pass** |
| Skip link is the first stop; Enter moves focus into the main content | **pass** |
| Consent: Tab reaches the first choice, Space selects it, ArrowDown moves to the second; Start is disabled until a choice is made | **pass** |
| Delete dialog: opens with focus on "Keep it"; Tab stays inside; Escape closes it and returns focus to Delete | **pass** |
| Question card: Enter on Skip moves focus to the note | **pass** |
| Phone width: Enter opens the menu with focus inside it; 25 Tabs stay inside; Escape closes it and returns focus to the menu button | **pass** |
| Shift+Tab visits the same stops in reverse (recipe screen, 41 stops) | **pass** |
| **Total** | 81 / 81 walks, **20 / 20** scenario checks |

**Observation (mock only, not a defect).** At 1280 px the sidebar's Testing card (30 buttons) comes before the screen content in Tab order; the skip link jumps past it. The real app has no Testing card.

**What it does not cover.**
- A screen reader.
- A human's judgement of whether the order makes sense.
- Pointer and touch.

Sachi's manual walk-through (§ 5) stays open.

## 3. Review checklist for Mridul

Tick or comment. Screens are grouped as in `docs/design/screens.md`.

| # | Area | What to look at | States | OK / comment |
|---|---|---|---|---|
| R1 | Consent | The two choices are clear; Start stays disabled until one is chosen; refusal path | S1, consent-denied | |
| R2 | Recording state | Listening, paused, catching up, gap, mic lost and stopping are shown **in text**, not colour alone | S2, S3, rec-* | |
| R3 | Correction | Ghee 2 → 2½ shown with history; carrots "unchanged" tag; no other change | S4–S6 | |
| R4 | Cue question | The milk question appears at a pause; Confirm, Skip and note; the answer attaches before milk; milk amount "Not specified" | S7, S8, q-* | |
| R5 | Recipe | History, cook's quotes, play button, text-only and clip-unavailable variants, incomplete recipe | S9, recipe-* | |
| R6 | Home and delete | Recent recipe, delete confirmation, empty state | S0, home-* | |
| R7 | Language | हिंदी shows only Hindi (Devanagari), including the cook's words and the testing card; English shows only English; no Hinglish in either (v5, `copy-hi-devanagari.md` § 12) | all | |
| R8 | Accessibility | 44 px targets, visible focus, labels on all controls, polite and alert live regions, `lang` on every language span | all | |
| R9 | Copy tone | Polite आप, short sentences, honest limits ("यह अपने-आप एन्क्रिप्ट नहीं होता") | all | |
| R10 | Visual direction | Phase 1 v4 palette, sidebar, cards and motion kept | all | |

## 4. Mock versus the real app on `main`

The real app (Codex PRs #9 and #13, D-028) uses Devanagari for Hindi, like the mock, so **the language decision is consistent**.

**D3, applied.** The mock now uses the app's Hindi words. 40 strings changed in `web/mock/`, in the हिंदी mode only. The full table is in `docs/design/copy-hi-devanagari.md` § 10. The main changes:

| Concept | Mock before | Mock now (the app's word) |
|---|---|---|
| Save | सेव करें | सहेजें, सहेजी गई |
| Delete a recipe | डिलीट करें | मिटाएँ (the app uses हटाएँ only to *remove* a step or photo) |
| Voice clips | क्लिप | आवाज़ |
| Not specified | बताया नहीं | नहीं बताया |
| Cue | निशानी | संकेत |
| Needs confirmation | पक्का नहीं | पुष्टि करें |

**Differences that remain, by scope:**

| Topic | Mock | Real app | Why it stays |
|---|---|---|---|
| Urdu | not in mock | English, हिंदी, اردو (D-028) | The mock is the design reference for Hindi and English |
| Decision trace | Sample "How this was decided" | Live "How Miraaz decided" | The real app covers it |

## 5. Still needed before T11 is done

| Item | Who | Status |
|---|---|---|
| Mridul's review | Mridul | **Approved** (relayed 20 Dec) |
| D3: one vocabulary for mock and app | Mridul / Sachi | **Done** |
| Native-reader check of the mock's Hindi (`docs/design/copy-hi-devanagari.md` §§ 9–10) | A native Hindi reader | Pending; request in `docs/qa/native-review-request.md` |
| Automated keyboard check | Sachi | **Done** (§ 2a): 81 / 81 walks, 20 / 20 scenario checks |
| Manual keyboard walk-through: Tab through every state, judge the order, try a screen reader (Narrator or NVDA) on S1, S7 and S9 | Sachi (human check) | Pending |
| Mark T11 done in `TEAM.md` | Sachi | After the two items above |
