# Miraaz | Existing solutions and differentiation
19 December 2026 • Product and research handoff • Read alongside the service plan

## How close are existing products?

Several products already turn family narration into recipes. Some also ask follow-up questions and preserve the original voice. Miraaz has a narrower question to answer. Can the cook correct an earlier assumption mid-sentence, with only a microphone, and leave every unrelated step intact?

> Make one demonstrable promise. When the cook corrects what went into the grinder, Miraaz revises the affected steps, preserves the rest and lets the family hear the evidence.

> DECISION NEEDED (owner): Is "mid-sentence" correction (one utterance) required, or are the separate a3/a4 events in handoff Fixture A enough? A proposed fixture is in handoff section 11. (audit M2)

### Products and capture methods

| Product | Published approach | What Miraaz should demonstrate |
|---|---|---|
| Samaan Pantry | Records at the stove or accepts a voice note. Supports mixed Hindi, Urdu, Punjabi and English. Preserves household approximations. | Match its restraint on quantities. Add a visible correction to an earlier ingredient lot during capture. |
| Nivaala | The Indian App Store listing describes voice input across 20+ Indian languages, structured recipes and a private family archive. | Show how a follow-up recovers a missing sensory cue. Multilingual family storage alone is established. |
| Pinch & Pour | Turns unordered narration at the stove into editable steps, flags uncertain transcription and states that it discards the recording after transcription. | Offer optional, consented playback of the exact cue. Test the text-only fallback when retention is declined. |
| Talecipe | Combines narration and dish photos, asks up to three short questions for missing information and lets the cook review before publishing. | Start with no photo. Ask only a question whose answer changes an instruction. Count unnecessary interruptions. |
| Baker | Captures speech or text while cooking, proposes structured recipe variations and asks before saving. | Distinguish a confirmed recipe variant from two unresolved hypotheses about the same event. |
| Tiffin | Dish-specific forms prompt for relevant details like soaking, whistles and tadka. | Borrow the domain awareness, then use those fields to decide what to ask instead of presenting a long form. |

This review uses published descriptions. The products were not tested hands-on. A feature missing from a public description may still exist. No claim about proprietary internals or market-wide novelty follows from this comparison.

Sources: [Samaan Pantry](https://samaan.tech/work/pantry) · [Nivaala](https://apps.apple.com/in/app/nivaala/id6740886723) · [Pinch & Pour](https://www.pinchandpour.app/) · [Talecipe](https://talecipe.com/) · [Baker](https://baker-app.com/) · [Tiffin](https://play.google.com/store/apps/details?id=com.waenx.maakirasoi)

## The closest prototypes and research

### Direct comparisons

**Homecookd.** Its Devpost team describes video from a phone or glasses, questions in quiet moments, Gemini extraction of timestamped steps and retrieval of the cook's own clips. It already targets low-friction family capture. Miraaz has a harder constraint. With no video of the preparation, it must represent what was never seen, then recover only what the cook confirms.

**MeasureBack.** This prototype describes phone interviews, source quotations, evidence-linked corrections and deterministic Python validation of household quantities. Its walkthrough uses an authored conversation. A credible comparison would use an unedited live correction and show the changed graph while someone is still speaking.

**KunalAI’s Andaaz Se.** A public prompt workflow already turns WhatsApp narration into a family recipe, flags unspecified quantities and asks the family about missing cues. It is a useful inexpensive baseline. Give it the same transcript as Miraaz and count what a beginner still cannot do.

### Prior research

| Work | What it establishes | What remains to test |
|---|---|---|
| Mise en Place and the 2024 LREC-COLING recipe graph parser | Actions, entities and their dependencies can be recovered from procedural text. | Can evidence-linked structure be repaired incrementally as speech changes? |
| Aligning Actions Across Recipe Graphs | Matches corresponding actions across different written recipes. | Compare the same stage across references, including when grinding occurs. |
| Kojima et al. and EPIC-SOUNDS | Cooking-event classifiers and structured procedure recognition predate this project. Kitchen sound annotations support evaluation. | Does a mixer cue actually help after controlling for unrelated appliances? |
| PrISM, UIST 2025 | Watch sensing and dialogue can update progress estimates. In the application study, participants first listed steps. | Can a phone help author the unknown procedure itself, with no predefined family recipe? |

Do not claim the first voice cookbook, first recipe graph, first correction mechanism or first camera-free tracker. The testable contribution is the combination and whether it improves accuracy or effort.

Sources: [Homecookd](https://devpost.com/software/homecookd) · [MeasureBack](https://devpost.com/software/measureback) · [Andaaz Se workflow](https://kunalai.in/learn/andaaz-se/) · [Mise en Place](https://homes.cs.washington.edu/~yejin/Papers/emnlp15_cooking.pdf) · [Graph parser](https://aclanthology.org/2024.lrec-main.517/) · [Action alignment](https://aclanthology.org/2021.emnlp-main.554/) · [Kojima](https://link.springer.com/chapter/10.1007/978-3-319-19066-2_64) · [EPIC-SOUNDS](https://arxiv.org/abs/2302.00646) · [PrISM](https://rikuarakawa.com/resource/paper/prism_uist2025_paper.pdf)

## What to prove in the video

### Use winter halwa for the story

A first-time cook hears “ab doodh daalo” and cannot see how Dadi decided it was time. Miraaz asks what changed in the carrots, attaches her answer to the earlier milk step and lets the beginner replay it next winter. Show how the cook supplied the detail a microphone missed.

| Time | Working scene | Judging criterion |
|---|---|---|
| 0:00–0:18 | A beginner reaches the word “now” in a family recipe. Show what they cannot reproduce. | Idea and seasonal impact |
| 0:18–0:55 | One tap, name the dish, speak naturally. A recipe entry appears while listening continues. Show the actual Strands or AWS operation and its event ID. | Built on AWS and usability |
| 0:55–1:30 | Two spoonfuls become two and a half. Reopen the history. The carrot amount remains unchanged. | Execution and correction |
| 1:30–2:10 | Ask what the carrots looked like before milk. Link the answer to that step. Skip the photo. | Capturing an otherwise missing cue |
| 2:10–2:50 | Have another person reopen the recipe and play the original cue. End on a measured result or a clearly stated limitation. | Complete workflow and video clarity |

> DECISION NEEDED (owner): Which storyboard is final, this 5-shot cut or the 7-shot cut in handoff section 13 (which adds an ambiguity/graph shot at 1:10–1:36)? (audit M1)

### Use butter chicken for the stress test

Record a mixer, then “teen chaar pyaaz”. Later say the mixer was for ginger and garlic. The onion preparation must return to unknown. Reserve some onion for crispy garnish. Confirm the garnish was thinly sliced and the gravy portion diced. Score the system on its ability to change only the affected facts. A final photo of smooth gravy cannot establish the original onion cut.

Compare the same utterances in a transcript-only baseline, live graph without questions and live graph with a question. Keep the model constant where possible. Compare before and after the extra answer separately so that more information is never mistaken for a better algorithm. Record correct facts, invented facts, unnecessary edits, beginner success, interruptions, time and cost.

**For the receiving agent.** Implement the correction test before adding new features. Keep the original handoff as the product specification. Use the service plan for runtime choices. Preserve failures as regression cases. Never represent a proposed feature or competitor description as a measured result.

Sources: [Winter Hacks](https://www.wemakedevs.org/aws/winter) · [Entry and video requirements](https://www.wemakedevs.org/aws/winter/rules)
