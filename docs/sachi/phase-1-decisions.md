# Phase 1 decisions needed before implementation (Sachi)

Date: 20 Dec 2026 · Branch `sachi/my-tasks` · **Proposal only. No code has been changed.**
The mock (`web/mock/`) and all teammate files are as they were at the last review. Not merged into `main`. Phase 2 has not started.

**Outcome of § 1 and § 2 (Sachi, 20 Dec 2026):** हिंदी mode shows Hindi in Devanagari, **replacing** Hinglish (two choices: English and हिंदी, not the three-choice design below). Implemented and tested: see `phase-1-final-report.md` § 1.5 and § 4.7. Because Hinglish is no longer displayed, the Hinglish corrections in § 2 are not needed for the mock; their content (encryption sentence, fuller clips line, polite Pause/Resume) is in the Devanagari. § 3 (animation) and § 4 are still open, except S4 (Sachi allowed the `mock.js` text change) and M4/M5 (now: Mridul reviews the decision and the copy).

---

## 1. Devanagari support

**Can English, Hinglish and Devanagari all be supported while only the selected one shows? Yes.** The mock already shows one of two languages per string; the same mechanism extends to three. If a string has no Devanagari yet, it falls back to Hinglish, so nothing ever goes blank.

### Proposed design
- Language values: `en` (English), `hi` (Hinglish, as today, so saved choices keep working), `dv` (Devanagari, new).
- Each translatable string gets a third span: `<span class="hi" lang="hi-Latn">…</span><span class="en">…</span><span class="dv" lang="hi">…</span>`.
- A span on its own (no partner) always shows, as today.
- Three language cards on Home (English · Hinglish · हिंदी) and three buttons in the sidebar switch. This assumes Mridul picks "three choices" (D2).

### Changes per file

| File | Change | Size |
|---|---|---|
| `web/mock/mock.js` | (1) `setBi()` also fills a `.dv` span when one exists, keeping old pairs working. (2) Every two-item text array gets a third item: `MILK_Q`, `STATUS` (5), `Q` (3), `CHOICES` (4), plus the inline pairs for "catching up" (line 130) and Pause/Resume (line 134). (3) `#cue-state` (line 149) writes English with `textContent`: switch it to the three-span pattern. (4) Announcements: `announce()` takes one English string today. It would pick the text for the selected language and set `lang` on the live region. That means the `A` table (21 messages) plus 5 inline strings (lines 156, 185, 186, 187, 264) become three-language entries. **No state, timing or logic changes.** | About 40 lines |
| `web/mock/index.html` | Add a `.dv` span to the 69 existing Hinglish/English pairs. Add Hinglish and Devanagari spans to the 41 product strings that are English-only today (§ 2b). Add the third language card and switch button. Split `#cue-state` into three spans | About 115 text spans; no IDs change |
| `web/mock/ui.js` | Accept `dv`; sync three cards and three buttons; set `<html lang>` to `en` / `hi-Latn` / `hi`; swap the accessible names it sets ("Collapse sidebar", "Open menu", "Delete Gajar ka halwa") from a small 3-language table | About 30 lines |
| `web/mock/mock.css` | Hide rules for three languages (paired spans only), Hinglish fallback when no `.dv` exists, slightly taller line height for Devanagari text | About 10 lines |
| Docs | `copy.md`: Devanagari column or link to the approved draft. `copy-hi-devanagari.md`: mark approved strings, add the one mock-only announcement it misses ("Answer noted (mock: no change applied)"). `screens.md` § 8b, `README.md`: three languages | Text only |
| Tests | Language checks for 3 modes; contrast and target audit in 3 languages × 2 themes × 2 widths; a scan that Devanagari mode shows no Roman Hinglish apart from the cook's quotes and the brand name; the 26 behaviour checks again | Scratchpad harnesses |

### What stays the same
All IDs, `data-go` state names, deep links, interactions, the two live regions, the cook's quotes (verbatim, D3), the testing controls (English) and the brand name.

### What it costs
- `mock.js` would no longer be byte-identical. The "unchanged `mock.js`" rule must be lifted for this one change. Proof of safety would then be the 26 behaviour checks plus the ID and state fingerprint, not the checksum.
- Effort: about 1.5–2 hours including tests.

### Prerequisites
1. Mridul answers Q-C1 and D1–D6 (`copy-hi-devanagari.md` § 7).
2. A native Hindi reader checks the draft.
3. Sachi approves changing `mock.js`.

**Alternative, if `mock.js` must stay frozen:** static labels only. Devanagari would cover `index.html` and `ui.js` text, while status lines, questions and announcements stay Hinglish/English. Not recommended: the cook would see mixed scripts on the recording screen.

---

## 2. Hinglish corrections (proposed; English unchanged)

### 2a. Corrections to existing Hinglish

| Key | Current Hinglish (exact) | Proposed Hinglish | English (unchanged) | Priority |
|---|---|---|---|---|
| `consent.retention` | Sab kuch isi laptop par rahega, jab tak aap delete na karein. | Sab kuch isi laptop par rahega, jab tak aap delete na karein. **Yeh apne-aap encrypt nahi hota.** | Everything stays on this laptop until you delete it. It is not encrypted automatically. | **Required:** the privacy fact is missing in Hinglish (rule 8, Q-C4) |
| `consent.clips_yes` | Haan, clips save karein | Haan, clips save karein, **taaki ghar waale aapke apne shabd sun sakein** | Yes, save clips, so family can hear your own words | **Recommended:** tells the cook why clips are saved |
| `consent.clips_text_only` | Sirf text, clips nahi | Sirf text: **recipe rahegi, clips save nahi hongi** | Text only: keep the recipe without saved clips | Optional: matches the English meaning |
| `rec.pause` | Roko | **Rokein** | Pause | Recommended: polite, like every other button ("karein", "dein") |
| `rec.resume` | Phir se suno | **Phir se sunein** | Resume | Recommended: same reason |
| `home.recent_heading` / `nav.saved` | Saved recipes *(English in the Hinglish column)* | **Save ki hui recipes** | Saved recipes | Recommended |
| `home.status_saved` | Saved · {date} *(English)* | **Save hui · {date}** | Saved · {date} | Optional |

### 2b. Product strings with no Hinglish at all (shown in English in Hinglish mode)

| Key | English (unchanged) | Proposed Hinglish |
|---|---|---|
| `nav.skip` | Skip to main content | Main hisse par jaayein |
| `mode.mock_banner` | Design mock · sample data, not a live result | Design mock · sample data, asli nateeja nahi |
| `recipe.open_question` (new) | Question left open: {question} | Khula chhoda gaya sawaal: {question} |
| `recipe.open_cue` (new) | Cue before milk: Needs confirmation | Doodh se pehle ki nishani: Pakka nahi |
| `recipe.open_item` | Milk amount: Not specified | Doodh ki matra: Bataya nahi |
| `recipe.decided_agent` | Proposed by the Strands agent (local model), then checked by Miraaz rules | Strands agent (local model) ne sujhaaya, phir Miraaz ke niyamon ne jaancha |
| `recipe.decided_rules` | Decided by Miraaz rules, no model | Miraaz ke niyamon se tay hua, koi model nahi |
| Accessible names | Collapse / Expand sidebar · Open / Close menu · Delete {title} | Sidebar chhota karein / bada karein · Menu kholein / band karein · “{title}” delete karein |
| Announcements (22) | e.g. "Added: ghee, 2 chamach" | e.g. "Joda gaya: ghee, 2 chamach" (full list prepared on approval) |

Kept as-is in Hinglish (common loanwords): "Recipe", "Settings", "Sample", "Delete".
`recipe.text_only`, `recipe.clip_unavailable` and `recipe.playing` already have Hinglish in `copy.md`; the mock shows English only because `mock.js` writes them (fixed by the change in § 1, item 3).

**Approval:** Mridul approves copy; Sachi then edits `copy.md`. The retention line should be fixed even if Devanagari is not approved.

---

## 3. Animation: the 1-second Home entrance

**Recommendation: play the full entrance only on the first screen of a visit, and use a short screen change after that.**

| Option | Effect | Verdict |
|---|---|---|
| Keep as is (about 1 s, replays on every screen change) | Impressive once; feels slow when the family moves between Home and Recipe, or the cook goes back and forth | Not recommended |
| Shorten everywhere to about 0.4 s | Faster, but the first impression is flatter | Acceptable |
| **First view: full staggered entrance (trimmed from about 1.0 s to about 0.8 s). Later screen changes: a single 0.3 s fade and slide, no stagger** | Demo keeps its first impression; navigation feels instant; live recording feedback (new step pop-in, gold glow) is unchanged because it carries meaning | **Recommended** |

- **How:** `ui.js` adds a class after the first entrance finishes, and the stagger rules in `mock.css` apply only before that class is set. No `mock.js` change.
- **"First visit":** per page load, not per day. A remembered flag would hide the entrance on every demo rerun.
- **Unchanged:** reduced motion still turns all motion off.
- **Effort:** about 20 minutes plus re-running the motion checks.

---

## 4. Remaining Phase 1 items and who decides

### Needs Sachi's manual review or action

| # | Item |
|---|---|
| S1 | **Approve or change the decisions in this document** (§§ 1–3) |
| S2 | **Keyboard walk-through:** Tab through S0 → S9, the sidebar, the drawer and the testing card (about 10 min) |
| S3 | Open the mock on a real laptop screen and a real phone with motion on (headless checks cannot judge feel, touch or real GPU) |
| S4 | Decide whether to lift the "`mock.js` unchanged" rule for the Devanagari change (§ 1) |
| S5 | Send the live-regions handoff note to Claude (`phase-1-t11-report.md` § 5) |
| S6 | Keep or discard screenshots and motion frames (temporary folder) |
| S7 | Git safety review, then approve commit and PR |
| S8 | Set the T11 row in `TEAM.md` (PR #5 is merged, so this is now possible; not part of this push) |

### Needs Mridul's approval

| # | Item |
|---|---|
| M1 | **T11 review gate:** `screens.md`, `copy.md`, the mock |
| M2 | The 13 proposed copy rows for the redesign (language cards, sidebar, Settings) |
| M3 | Open copy questions Q-C1–Q-C5 and design defaults D-S1–D-S7 (including हिंदी as default) |
| M4 | **Devanagari:** Q-C1 and D1–D6 (show it at all; three choices or two; transliterate quotes; retention line; polite buttons; "सामग्री") |
| M5 | **Hinglish corrections** in § 2 (at least the retention privacy line) |
| M6 | Sidebar in the real UI, and a guard against leaving a recording (with Claude, T04) |
| M7 | PR #5 (merged) flags F20–F26: Strands trace panel in T11 scope, not yet in the mock; who wires `web/`; live regions in Claude's UI; preselected consent |

### Needs someone else
| # | Item | Who |
|---|---|---|
| O1 | Check the Devanagari draft | A native Hindi reader |
| O2 | Confirm Phase 0 defaults (demo script, mock location, consent default) | Team |

### Order of work once approved
1. Sachi: S1, then S2 and S3.
2. Mridul: M1–M5. O1 runs in parallel.
3. Implement what was approved (Hinglish fixes, animation, Devanagari if M4, O1 and S4 allow).
4. Re-run all checks.
5. S7 Git review.
