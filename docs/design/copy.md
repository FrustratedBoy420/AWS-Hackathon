# Miraaz copy list (T11)

Every string the screens show, by key. The key names are shared with `docs/design/screens.md` and the mock in `web/mock/`.
Status: **draft, Phase 1**, 20 Dec 2026. Owner: Sachi (design role). Culinary and Hindi review: Mridul (T13). Lines marked **[review]** need his eye.

Sources: `references/TEAM-FREEZE.html` (consent text, question wording, labels), `docs/design.html` (session workflow), `AGENTS.md` (hard rules), `.claude/agents/miraaz-design.md` (tone). Where a string comes from the owner's local handoff, which is not in the repo, it says "(PRD, reference)".

## Rules for all copy

1. **Short, warm, curious, neutral.** Ask like a curious grandchild, not a form. Never praise something nobody observed ("Bahut badhiya!" is out).
2. **Never invent facts.** No millilitres for "chamach", no milk amount, no cook time, no percentages. Unknown is said plainly: "Not specified".
3. **Keep the cook's words.** "chamach", "katori", "bhuno" stay as spoken. An English gloss may follow in brackets on the family screen only. *(Mock v5: superseded in the design mock by Sachi's decision of 20 Dec 2026, see `copy-hi-devanagari.md` § 12. The real app is unchanged.)*
4. **Never imply an ingredient was used.** Questions stay neutral ("kaise pata chala", not "kitni der bhuna?").
5. **Honest mode labels on every screen.** Mock, replay and text mode are always named.
6. **State in words, not colour alone.** "Listening", "Paused", "Corrected", "Not specified" are always written out.
7. **The app's own questions are never the cook's evidence.** Copy must not quote a question back as if the cook said it.
8. **Claims about privacy must match the build.** "On this laptop" is only true if ASR and the model run locally. The T18 check must verify it before release.

## Which language shows where (default, [review])

- **Decided (Sachi, 20 Dec 2026):** one language at a time, chosen by the user: **English**, or **हिंदी = Hindi in Devanagari**. The Devanagari text is in `docs/design/copy-hi-devanagari.md` and is what the mock shows. The Hinglish column in the tables below is kept as a record and as the source the Devanagari was written from; it is **no longer displayed**.
- The cook's own words (dish name, ingredients, quotes) are shown verbatim in the script ASR produced, in both languages. *(Mock v5: superseded, see `copy-hi-devanagari.md` § 12.)*
- *Earlier default, superseded:* Hinglish (Latin script) on the cook's screens with English as a second line; English first on the family screens.

## Mode and banner

| Key | Hinglish | English | Note |
|---|---|---|---|
| `app.name` | Miraaz | Miraaz | |
| `mode.live` | Live mic | Live microphone | Shown on every screen while recording (WORKFLOWS § 5) |
| `mode.replay` | Pehle ki recording | Prerecorded audio replay, processed by Miraaz | TEAM-FREEZE honesty label |
| `mode.text` | Text mode | Text mode · typed lines | Labelled text adapter |
| `mode.mock_banner` | — | Design mock · sample data, not a live result | Mock only. Must never be removed from the mock |

## Home (family member, reopen)

| Key | Hinglish | English |
|---|---|---|
| `home.title` | Ghar ki recipes | Family recipes |
| `home.record_button` | Recipe record karein | Record a recipe |
| `home.recent_heading` | Saved recipes | Saved recipes |
| `home.empty` | Abhi koi recipe nahi. Pakate hue record karein. | No recipes yet. Record one while you cook. |
| `home.status_saved` | Saved · {date} | Saved · {date} |
| `home.status_incomplete` | Adhoori · {n} baatein process nahi huin | Incomplete · {n} phrases not processed |
| `home.delete` | Delete | Delete |
| `home.delete_confirm` | “{title}” delete karein? Recipe, awaaz ki clips aur history is laptop se hat jaayengi. Wapas nahi aayengi. | Delete “{title}”? This removes the recipe, its voice clips and its history from this laptop. This cannot be undone. |
| `home.delete_yes` | Haan, delete karein | Delete |
| `home.delete_no` | Rehne dein | Keep it |

## Consent

The base text is from TEAM-FREEZE: *"Microphone audio is processed on this device. Save short voice clips with this recipe? Choose text only to keep the recipe without saved clips."* It is split into keys below.

| Key | Hinglish | English | Note |
|---|---|---|---|
| `consent.title` | Shuru karne se pehle | Before we start | |
| `consent.processing` | Miraaz is laptop ke mic se sunega. Aapki awaaz yahin, isi laptop par, text mein badli jaati hai. | Miraaz listens through this laptop's microphone. Your voice is turned into text here, on this laptop. | True only for the local build (rule 8) |
| `consent.clips_question` | Kya recipe ke saath aapki awaaz ki chhoti clips save karein? | Save short voice clips with this recipe? | TEAM-FREEZE |
| `consent.clips_yes` | Haan, clips save karein | Yes, save clips, so family can hear your own words | Radio option. Default: **none selected**; the cook must choose |
| `consent.clips_text_only` | Sirf text, clips nahi | Text only: keep the recipe without saved clips | TEAM-FREEZE |
| `consent.retention` | Sab kuch isi laptop par rahega, jab tak aap delete na karein. | Everything stays on this laptop until you delete it. It is not encrypted automatically. | (PRD/TECHNICAL, reference) on retention and encryption. [review] |
| `consent.start` | Recording shuru karein | Start recording | Disabled until a clip choice is made |
| `consent.cancel` | Rehne dein | Cancel | No microphone request on cancel |
| `consent.mic_hint` | Ab browser mic ki permission maangega. Camera kabhi nahi chalega. | Next, your browser will ask for microphone permission. Miraaz never uses the camera. | |

## Recording (cook's screen)

| Key | Hinglish | English | Note |
|---|---|---|---|
| `rec.listening` | Sun rahe hain | Listening | Always text plus icon, never colour alone |
| `rec.paused` | Ruka hua · abhi nahi sun rahe | Paused · not listening | |
| `rec.elapsed_label` | Recording ka samay | Recording time | Value as `mm:ss` |
| `rec.pause` | Roko | Pause | |
| `rec.resume` | Phir se suno | Resume | |
| `rec.stop` | Band karke save karein | Stop and save | |
| `rec.opening_prompt` | Aaj kya bana rahe hain? | What are you cooking today? | design.html, line 1 |
| `rec.latest_label` | Abhi suna | Last heard | Shows the latest final phrase, not a transcript wall |
| `rec.catching_up` | Sun rahe hain · {n} baatein samajh rahe hain | Still listening · processing {n} phrases | (PRD, reference) |
| `rec.pending` | Abhi joda nahi | Not added yet | On an utterance whose proposal timed out or failed. Never shown as agreement |
| `rec.gap` | Yahan awaaz chhoot gayi ({from}–{to}). Zaroori ho toh dobara bolein. | Audio missed ({from}–{to}). Please repeat it if it mattered. | No silent drops |
| `rec.mic_denied` | Mic ki permission nahi mili, isliye kuch record nahi ho raha. Browser mein mic allow karein, ya wapas jaayein. | Microphone permission was not given, so nothing is being recorded. Allow the microphone in your browser, or go back. | R1: denial starts no recording |
| `rec.mic_lost` | Mic ruk gaya. Recording {time} par band hui. Jo pehle suna, woh save hai. | Microphone disconnected. Recording stopped at {time}. Everything heard before that is kept. | |
| `rec.stopping` | Band kar rahe hain · {n} baatein baaki | Stopping · finishing {n} phrases | |
| `rec.stop_incomplete` | {n} baatein process nahi ho paayin. | {n} phrases could not be processed. | |
| `rec.save_incomplete` | Adhoori recipe save karein | Save as incomplete | Explicit choice, never automatic |
| `rec.card_heading` | Ab tak ki recipe | Recipe so far | |

## Question card

| Key | Hinglish | English | Note |
|---|---|---|---|
| `q.label` | Ek sawaal | One question | |
| `q.milk_cue` | Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi? | Before adding the milk, how did you know the carrots were ready? | Exact wording from TEAM-FREEZE. **Do not reword** without Mridul [review] |
| `q.answer_hint` | Bas bol dijiye, hum sun rahe hain. | Just say it out loud. Still listening. | Mic stays live |
| `q.skip` | Chhod dein | Skip | Leaves the cue unknown; never re-asked |
| `q.attach_prompt` | Kya ise "{step}" se jodein? | Attach this to “{step}”? | Shown with the quote when an answer is unclear |
| `q.confirm` | Haan, jodein | Yes, attach | |
| `q.which_ghee` | Shuru wala ghee ya baad wala? | The first ghee or the later one? | TEAM-FREEZE |
| `q.ghee_first` | Shuru wala | The first one | |
| `q.ghee_later` | Baad wala | The later one | |
| `q.dahi_or_dhai` | Dhai chamach ghee, ya dahi? | Two and a half spoons of ghee, or yogurt (dahi)? | TEAM-FREEZE. No change until answered |
| `q.dhai_ghee` | Dhai chamach ghee | 2½ chamach ghee | |
| `q.dahi` | Dahi | Dahi (yogurt) | |
| `q.skipped` | Theek hai, ise khula chhod diya. Dobara nahi poochenge. | Okay, left open. We won't ask again. | |

## Recipe (family member's screen)

| Key | Hinglish | English | Note |
|---|---|---|---|
| `recipe.heading` | {dish} | {dish} | e.g. "Gajar ka halwa", from the cook's words |
| `recipe.ingredients_heading` | Samaan | Ingredients | |
| `recipe.steps_heading` | Vidhi | Method | |
| `recipe.not_specified` | Bataya nahi | Not specified | Milk amount in the demo |
| `recipe.needs_confirmation` | Pakka nahi | Needs confirmation | Plays the quote |
| `recipe.unchanged` | Badla nahi | Unchanged | Carrots after the ghee correction |
| `recipe.cue_label` | Kaise pata chale | How to tell it's ready | Shown **before** the milk step |
| `recipe.play_cue` | Unki awaaz mein sunein | Play the cook's words | Accessible name: “Play clip: {quote}” |
| `recipe.text_only` | Sirf text save hua | Saved as text only | When clips were declined |
| `recipe.clip_unavailable` | Clip nahi mili | Voice clip unavailable | Never fabricate audio |
| `recipe.history_heading` | Badlav | Changes | |
| `recipe.history_row` | {old} → {new} {unit} · {time} | {old} → {new} {unit} · {time} | e.g. "2 → 2½ chamach · 00:41" |
| `recipe.original_words` | Asli shabd | Original words | Quote shown verbatim |
| `recipe.open_items_heading` | Abhi pata nahi | Still unknown | Unanswered gaps stay visible |
| `recipe.details_toggle` | Yeh kaise tay hua | How this was decided | Collapsed by default |
| `recipe.decided_agent` | — | Proposed by the Strands agent (local model), then checked by Miraaz rules | Use only if the build really did this (rule 8) |
| `recipe.decided_rules` | — | Decided by Miraaz rules, no model | Rules output is never shown as agent output (AGENTS rule 6) |
| `recipe.corrected_badge` | Sudhaara gaya | Corrected | Text badge, not colour alone |

## Screen-reader announcements (`aria-live="polite"`, committed changes only)

| Key | English text | Example |
|---|---|---|
| `live.step_added` | Added: {summary} | "Added: ghee, 2 chamach" |
| `live.corrected` | Changed {ingredient} from {old} to {new} {unit} | "Changed ghee from 2 to 2 and a half chamach" |
| `live.question` | Question: {text} | the `q.milk_cue` text |
| `live.cue_attached` | Cue added before {step} | "Cue added before milk" |
| `live.saved` | Recipe saved | |

Fractions: show "2½" on screen. In announcements and accessible names write "2 and a half", because some screen readers skip "½".

## Units and quantities (display rules)

- "chamach", "katori", "kilo" stay as spoken. On the family screen add a gloss once, for example "chamach (spoon, size not stated)". Never convert to ml or grams.
- Ranges stay ranges: "teen chaar" → "3–4".
- Qualitative amounts stay words: "thoda" → "thoda (a little)". Never a number.
- Unknown → `recipe.not_specified`. Never blank, never "0".

## Keys added after the screen spec review

| Key | Hinglish | English | Where |
|---|---|---|---|
| `nav.back` | Wapas recipes par | Back to recipes | Recipe, Back button |
| `home.deleted` | Recipe delete ho gayi | Recipe deleted | Announcement after delete |
| `consent.mic_denied_retry` | Mic allow karke dobara "Recording shuru karein" dabaayein. | Allow the microphone, then press “Start recording” again. | Consent, after denial |
| `rec.empty_stop` | Kuch record nahi hua, isliye kuch save nahi kiya. | Nothing was recorded, so nothing was saved. | Stop with nothing captured |
| `rec.title_set` | Recipe: {dish} | Recipe: {dish} | Announcement when the dish is heard |
| `rec.heading` | Recipe record ho rahi hai | Recording a recipe | Recording screen `<h1>` (added after the mock build) |
| `rec.cue_added` | Nishani judi | Cue added | Tag on the live card's milk step after the answer |
| `nav.skip` | — | Skip to main content | Skip link on every screen |
| `recipe.playing` | Chal raha hai | Playing | ▶ button state while the clip plays. The mock adds "(mock)" because it has no audio |

## Keys added for the v4 redesign (proposed, Mridul to review)

The v4 mock adds a sidebar and a language choice. The Hinglish column records the v4 text; the mock now shows the Devanagari from `copy-hi-devanagari.md` instead.

| Key | Hinglish | English | Where |
|---|---|---|---|
| `lang.title` | Apni bhasha chunein | Choose your language | Welcome screen, above the two cards |
| `lang.en_name` | English | English | Card and top-bar switch (same in both modes) |
| `lang.hi_name` | हिंदी | हिंदी | Card and top-bar switch; the only Devanagari, as the language's own name |
| `lang.en_sub` | Angrezi mein | Interface in English | Card subtitle |
| `lang.hi_sub` | Roman lipi mein (Hinglish) → देवनागरी में | In Roman script (Hinglish) → **In Devanagari script** | Card subtitle. Changed with the language decision, because the old text would be false |
| `nav.home` | Ghar | Home | Sidebar |
| `nav.record` | = `home.record_button` | = `home.record_button` | Sidebar, highlighted item |
| `nav.saved` | Saved recipes | Saved recipes | Sidebar; scrolls to the saved list on Home (no new feature) |
| `nav.recipe` | Recipe | Recipe | Sidebar; opens the sample recipe |
| `settings.heading` | Settings | Settings | Dropped in v5: the language switch moved to the top bar |
| `settings.language` | Bhasha | Language | Top-bar language switch: accessible group name (v5) |
| `theme.dark` (v5) | — | Dark theme | Top-bar theme toggle: accessible name and tooltip; `aria-pressed` shows the state |
| `nav.collapse` / `nav.expand` | — | Collapse sidebar / Expand sidebar | Accessible names only |
| `nav.open_menu` / `nav.close_menu` | — | Open menu / Close menu | Accessible names only (mobile drawer) |

Before the language decision these were still English in Hindi mode: the mode banner, the "Still unknown" items, the "How this was decided" lines, the cue playing state, "Sample", "Saved · date", "Delete", and all screen-reader announcements. All now have Hindi in Devanagari (`copy-hi-devanagari.md` §§ 4, 5, 9); only the testing card stays English.

## Open questions for Mridul (copy)

- **Q-C1 (decided by Sachi, 20 Dec 2026):** हिंदी mode shows Hindi in Devanagari instead of Hinglish. Copy in `docs/design/copy-hi-devanagari.md`, wired into the mock. Mridul's review and a native reader's check pending.
- **Q-C2:** Is `q.milk_cue` final as written? It is the TEAM-FREEZE wording, kept exactly.
- **Q-C3:** Is "Rehne dein" right for Cancel, or does "Wapas" read better for the cook?
- **Q-C4:** Retention line: may we say "not encrypted automatically" on the consent screen, or move it to a details link?
- **Q-C5:** Clip choice: no default selected, so the cook must choose. Confirm.

## Review notes (Phase 1)

- Written by the main session (Claude Opus), per the plan's allocation: wording carries privacy and culinary weight.
- Every key from the shared list has text. The five keys `screens.md` asked for beyond that list were added in review (section "Keys added after the screen spec review").
