# Miraaz design mock (T11)

A static, clickable design mock of the four screens (Home, Consent, Recording, Recipe).
It is a design artefact, not the product.

## Open it
Double-click `index.html` (works from `file://`). No server, no install, no network. It reads the app's bundled fonts (`../fonts`) and kitchen photographs (`../kitchen`), so open it from inside the repo's `web/` folder.

## What it is
- Sample data from the repo's 7-line demo (Gajar ka halwa). Marked "Sample".
- A testing card ("Mock state controls", marked "Testing only") docked at the bottom of the sidebar, to jump to any state. It lists S0–S9 and every edge state; Current state and Previous/Next stay pinned while you scroll the list. Open by default (your open/closed choice is remembered). On the collapsed sidebar it is one icon that expands the sidebar; on phones it is inside the menu drawer, and a state jump closes the drawer. It is grey and off-brand on purpose.
- One language at a time: pick English or हिंदी on the Home cards or with the switch in the top bar. हिंदी shows Hindi in Devanagari (`docs/design/copy-hi-devanagari.md`), including screen-reader announcements, button names, the page title and the testing card. Every section follows the chosen language, with no Hinglish: in हिंदी the cook's words are written in Devanagari (गाजर का हलवा, घी, चम्मच); in English they are translated (Carrot halwa, ghee, spoons). Only the language names on the switch and cards stay in their own script (English, हिंदी), so anyone can find their language. The choice is remembered in this browser.
- Light or dark theme: the sun/moon button in the top bar, next to the language switch. Until you choose, it follows the system setting; your choice is remembered in this browser. Both palettes are designed for WCAG 2.2 AA.
- Real food photographs on Home: three of the owner-approved kitchen photos from `web/kitchen/`. The sample dish has no photo of its own, so its row and recipe page show none, as in the app.
- A sidebar (Home, Record a recipe, Saved recipes, Recipe). It collapses on wide screens and becomes a menu drawer on phones. It only moves between existing screens: no new features.
- Motion (screen transitions, photographs settling in, theme and language cross-fades, the listening dot and waveform, new recipe steps) runs only if the system allows motion.
- Real behaviour for product controls where natural: Record, clips choice, Start, Cancel,
  Pause/Resume, Stop, row, Back, Delete dialog, Skip/Confirm, details toggle.

## What it is not
- No microphone, no camera, no audio, no speech recognition, no agent, no saved data.
- The play button does not play anything. It shows "Mock: no audio in this design mock".
- The timer does not tick. Elapsed times are sample values.
- The banner "Design mock · sample data, not a live result" is on every screen and cannot be dismissed.

## Deep links
Add `#state=<name>` to the URL to open a state directly, for example `index.html#state=S6` (ghee corrected) or `index.html#state=q-confirm`. Names are the `data-go` values in the mock panel. Unknown names open S0.

## States
- Walkthrough S0 to S9 (Next/Previous state buttons step through them).
- Home: list, empty, delete confirm, deleted (press Yes in the dialog).
- Consent: choosing, ready, denied.
- Recording: listening, paused, catching up (N=2), agent pending, gap, mic lost, stopping, stop incomplete.
- Question card: asked, confirm, skipped, answered, ambiguous target (ghee), ambiguous dahi.
- Recipe: with clip, text only, clip unavailable, incomplete, cue playing.

## Sources
- `docs/design/screens.md`: screens, element IDs, `data-state` values, walkthrough.
- `docs/design/copy.md`: all visible text (copy keys).
- `AGENTS.md`: hard rules and accessibility gate.

Files: `index.html`, `mock.css`, `mock.js` (state machine), `ui.js` (language, theme, sidebar), `README.md`. Files outside `web/mock/` are only read (fonts and photographs), never changed.
