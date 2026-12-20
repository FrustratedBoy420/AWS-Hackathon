# T11 review checklist: design mock, copy, accessibility, Devanagari

For Mridul's review of Sachi's T11 mock (`web/mock/`). Prepared 20 Dec 2026, 12:30 IST. **Review not received yet. No approval is implied by this file.**

`TEAM.md` done-when for T11: "Mock in `web/` reviewed by Mridul; 44 px targets, visible focus". On `main` the row reads "review (PR #9, #13; owner and accessibility review open)". It also says "The separate design mock and human review remain with Sachi and Mridul."

## 1. How to open it

Open `web/mock/index.html` in a browser. It needs no server and no network.
- Jump to any of the 27 states with `#state=<name>`, or use the Testing card.
- Switch language with the sidebar or the language cards.
- Theme follows the system light or dark setting.

## 2. Checks rerun today on the current files

Edge headless on Sachi's laptop, 20 Dec 12:00–12:20 IST. The files have not changed since the Phase 1 Devanagari update; `mock.js` SHA-256 still starts `0579b118`.

| Check | Result |
|---|---|
| Language test: 27 states and 9 interactions, both languages | **9 / 9 pass.** Hindi mode: 0 Latin interface strings (107 before Devanagari); 32 / 32 announcements in Devanagari with `lang="hi"`; accessible names in Hindi. English mode identical to the committed mock except the Hindi card's description |
| Behaviour test | **26 / 26** |
| UI test (reduced motion) | **41 / 41** |
| Contrast and target audit: 360 and 1280 px, हिंदी and English, light and dark, reduced motion | **8 / 8 clean.** Lowest contrast 5.27 light, 6.95 dark; 0 targets under 44 px; no sideways scroll (scrollWidth 345 at 360, 1265 at 1280) |
| `html-validate`, `node --check` on `mock.js` and `ui.js` | OK |
| External requests | none |
| Devanagari consistency (214 distinct words) | **0** words spelled two ways (nukta, chandrabindu) |

**About motion.** With animation on, the headless audit samples text and buttons mid-transition. In English mode it then reports false contrast "fails" on the language cards (1.0–2.2) and 43.6 px buttons. With reduced motion, or after the animation settles, all checks are clean. The real-time motion test from Phase 1 (30–31 / 31) is unchanged: same CSS.

**Objective defects found in this review: none.** No design file was changed in this pass.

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
| R7 | Language | हिंदी shows only Hindi (Devanagari); English unchanged; the cook's words stay as spoken (Roman) | all | |
| R8 | Accessibility | 44 px targets, visible focus, labels on all controls, polite and alert live regions, `lang` on every language span | all | |
| R9 | Copy tone | Polite आप, short sentences, honest limits ("यह अपने-आप एन्क्रिप्ट नहीं होता") | all | |
| R10 | Visual direction | Phase 1 v4 palette, sidebar, cards and motion kept | all | |

## 4. Mock versus the real app on `main`

The real app (Codex PRs #9 and #13, D-028) has moved on since the mock. It uses Devanagari for Hindi, like the mock, so **the language decision is consistent**. These differences are copy or scope choices, not errors, so nothing was changed.

| Topic | Mock (Sachi) | Real app on `main` | Recommendation |
|---|---|---|---|
| Hindi script | Devanagari | Devanagari | Consistent; keep |
| Save | सेव करें | सहेजें | Pick one term across both (decision D3). Recommended: the app's सहेजें, because it is what users see |
| Delete | डिलीट करें | हटाएँ | Same decision (D3). Recommended: हटाएँ |
| Not specified | मात्रा बताई नहीं | नहीं बताया | Same decision (D3) |
| Cue | निशानी | संकेत (once) | Same decision (D3) |
| Urdu | not in mock | English, हिंदी, اردو (D-028) | No mock change needed; the mock is the design reference for Hindi and English |
| Decision trace ("Strands trace panel" in the T11 row) | not in mock | "How Miraaz decided" exists | The real app covers it; adding one to the mock would be new scope |

If Mridul chooses the app's terms (D3), the mock change is small and reversible: about 25 strings in `web/mock/`, re-tested with the language test.

## 5. Still needed before T11 is done

| Item | Who |
|---|---|
| Mridul's review against § 3 | Mridul |
| Native-reader check of the mock's Hindi (`docs/design/copy-hi-devanagari.md` § 9) | A native Hindi reader |
| Manual keyboard walk-through, Tab through every state (Phase 1 report P1) | Sachi (human check) |
| D3: one vocabulary for mock and app | Mridul |
| Commit and PR of the Phase 1 work | Sachi (approval) |
