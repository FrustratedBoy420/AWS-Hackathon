# Miraaz copy · Hindi in Devanagari

**Status: adopted for the हिंदी mode (Sachi, 20 Dec 2026) and wired into the mock (`web/mock/`).** Still needs a native Hindi reader's check. Mridul approved D3 (one vocabulary with the app), applied in § 10. Sections 1 and 8 describe the state before wiring; § 9 records what was implemented.

**Original status: draft for review, not wired into the mock.** Written by Claude (Opus) for Sachi (T11). It needs Mridul's decision on Q-C1 (whether to show Devanagari at all) and a check by a native Hindi reader before use.
English and Hinglish copy in `docs/design/copy.md` are **unchanged**. This file only adds a Devanagari column, keyed to the same copy keys.

## 1. Gap analysis: what हिंदी mode shows today

Method: the mock was switched to हिंदी mode and every visible and screen-reader text was collected across all 27 states, the question outcomes (skip, confirm) and the playing state. A search of `index.html` and `mock.js` found one more string (`rec.empty_stop`).

| Group | Count | What happens today in हिंदी mode | Devanagari needed? |
|---|---|---|---|
| A. Interface copy with a Hinglish version | 69 strings | Shown in **Hinglish, Roman script** | **Yes**: § 3 |
| B. Product copy with **no Hindi version at all** | 41 strings (21 on screen, 20 announcements seen in the run) | Shown in **English** even in हिंदी mode | **Yes**: § 4. These also have no Hinglish yet |
| C. Screen-reader announcements | 22 message types: 20 messages were heard in the run, the rest are defined in `mock.js` (delete, clip unavailable, empty stop) | Always **English** (`mock.js`) | **Yes**: § 5 |
| D. The cook's own words (ingredient names, quantities, 7 spoken lines, dish name) | 15 strings | Roman script, as speech recognition produced them | **Policy decision**: § 6 |
| E. Testing controls ("Mock state controls") | 74 strings | English | **No.** Testing tool, not product |
| F. Brand and language names (Miraaz, English, हिंदी, Aa, अ) | 5 | Unchanged in every language | No |

**Already in Devanagari:** only the language name "हिंदी" and the glyph "अ" on the language card.

**Where the strings live** (matters for wiring later):
- In `index.html`: all static labels.
- In `mock.js`: status lines, questions and answer choices, and every announcement (`STATUS`, `Q`, `CHOICES`, `MILK_Q`, `A`). Its `setBi()` fills exactly two spans (`.hi`, `.en`). A third script needs either a change to `mock.js` or a separate text layer. **Not done**, because `mock.js` must stay unchanged in Phase 1.

## 2. Writing rules used for the Devanagari

1. Same meaning and tone as the approved Hinglish and English. Warm, short, neutral; polite forms (करें, दें, सुनें).
2. Common English loanwords stay as Indians write them in Devanagari: रेसिपी, रिकॉर्ड, माइक, लैपटॉप, ब्राउज़र, प्रोसेस. **Since D3 (§ 10)**, actions and recipe terms use the real app's words instead of loanwords: सहेजें (not सेव), मिटाएँ (not डिलीट), आवाज़ (not क्लिप), लिखे शब्द (not टेक्स्ट), संकेत (not निशानी).
3. **Miraaz** stays in Latin letters (brand name).
4. Numbers stay as Western digits (2, 2½, 00:52); in announcements fractions are words (ढाई), as `copy.md` already requires.
5. The cook's words are **not translated**, only written in another script, and only if approved (§ 6).
6. Nukta is used where standard (आवाज़, ज़रूरी, सिर्फ़, बाक़ी).

## 3. Group A: interface copy (Hinglish exists, Devanagari proposed)

### Home and navigation
| Key | Hinglish (current) | English (current, unchanged) | Devanagari (proposed) | Note |
|---|---|---|---|---|
| `home.title` | Ghar ki recipes | Family recipes | घर की रेसिपी | |
| `home.record_button` / `nav.record` | Recipe record karein | Record a recipe | रेसिपी रिकॉर्ड करें | |
| `nav.home` | Ghar | Home | घर | |
| `lang.title` | Apni bhasha chunein | Choose your language | अपनी भाषा चुनें | |
| `lang.en_sub` | Angrezi mein | Interface in English | अंग्रेज़ी में | |
| `lang.hi_sub` | Roman lipi mein (Hinglish) | In Roman script (Hinglish) | देवनागरी में | If Devanagari is added, the Hinglish card needs its own label (§ 7) |
| `settings.language` | Bhasha | Language | भाषा | |
| `home.empty` | Abhi koi recipe nahi. Pakate hue record karein. | No recipes yet. Record one while you cook. | अभी कोई रेसिपी नहीं है। खाना बनाते समय रिकॉर्ड करें। | |
| `home.delete_confirm` (question) | “{title}” delete karein? | Delete “{title}”? | “{title}” मिटाएँ? | |
| `home.delete_confirm` (detail) | Recipe, awaaz ki clips aur history is laptop se hat jaayengi. Wapas nahi aayengi. | This removes the recipe, its voice clips and its history from this laptop. This cannot be undone. | रेसिपी, उसकी आवाज़ और बदलावों का इतिहास इस लैपटॉप से मिट जाएँगे। ये वापस नहीं आएँगे। | |
| `home.delete_yes` | Haan, delete karein | Delete | हाँ, मिटाएँ | |
| `home.delete_no` | Rehne dein | Keep it | रहने दें | |
| `home.status_incomplete` | Adhoori · {n} baatein process nahi huin | Incomplete · {n} phrases not processed | अधूरी · {n} बातें प्रोसेस नहीं हुईं | Also the recipe's incomplete tag |
| `rec.empty_stop` | Kuch record nahi hua, isliye kuch save nahi kiya. | Nothing was recorded, so nothing was saved. | कुछ रिकॉर्ड नहीं हुआ, इसलिए कुछ सहेजा नहीं गया। | |

### Consent
| Key | Hinglish (current) | English (current, unchanged) | Devanagari (proposed) | Note |
|---|---|---|---|---|
| `consent.title` | Shuru karne se pehle | Before we start | शुरू करने से पहले | |
| `consent.processing` | Miraaz is laptop ke mic se sunega. Aapki awaaz yahin, isi laptop par, text mein badli jaati hai. | Miraaz listens through this laptop's microphone. Your voice is turned into text here, on this laptop. | Miraaz इस लैपटॉप के माइक से सुनेगा। आपकी आवाज़ यहीं, इसी लैपटॉप पर, लिखे शब्दों में बदली जाती है। | Privacy claim: T18 must verify (copy rule 8) |
| `consent.clips_question` | Kya recipe ke saath aapki awaaz ki chhoti clips save karein? | Save short voice clips with this recipe? | क्या रेसिपी के साथ आपकी आवाज़ भी रखें? | |
| `consent.clips_yes` | Haan, clips save karein | Yes, save clips, so family can hear your own words | हाँ, आवाज़ भी रखें | **Gap:** the Hinglish and Devanagari drop "so family can hear your own words". Optional fuller form: हाँ, आवाज़ भी रखें, ताकि परिवार आपके अपने शब्द सुन सके |
| `consent.clips_text_only` | Sirf text, clips nahi | Text only: keep the recipe without saved clips | सिर्फ़ लिखे शब्द, आवाज़ नहीं | |
| `consent.retention` | Sab kuch isi laptop par rahega, jab tak aap delete na karein. | Everything stays on this laptop until you delete it. It is not encrypted automatically. | सब कुछ इसी लैपटॉप पर रहेगा, जब तक आप इसे मिटा न दें। यह अपने-आप एन्क्रिप्ट नहीं होता। | **Gap, privacy:** the current Hinglish omits "not encrypted automatically". The Devanagari includes it, to match the English. Linked to Q-C4 |
| `consent.mic_hint` | Ab browser mic ki permission maangega. Camera kabhi nahi chalega. | Next, your browser will ask for microphone permission. Miraaz never uses the camera. | अब ब्राउज़र माइक की अनुमति माँगेगा। कैमरा कभी नहीं चलेगा। | |
| (consent hint, in mock) | Pehle ek vikalp chunein. | Choose one option to continue. | पहले एक विकल्प चुनें। | |
| `consent.start` | Recording shuru karein | Start recording | रिकॉर्डिंग शुरू करें | |
| `consent.cancel` | Rehne dein | Cancel | रद्द करें | |
| `rec.mic_denied` | Mic ki permission nahi mili, isliye kuch record nahi ho raha. Browser mein mic allow karein, ya wapas jaayein. | Microphone permission was not given, so nothing is being recorded. Allow the microphone in your browser, or go back. | माइक की अनुमति नहीं मिली, इसलिए कुछ रिकॉर्ड नहीं हो रहा। ब्राउज़र में माइक की अनुमति दें, या वापस जाएँ। | |
| `consent.mic_denied_retry` | Mic allow karke dobara "Recording shuru karein" dabaayein. | Allow the microphone, then press “Start recording” again. | माइक की अनुमति देकर फिर से “रिकॉर्डिंग शुरू करें” दबाएँ। | |

### Recording (cook's screen)
| Key | Hinglish (current) | English (current, unchanged) | Devanagari (proposed) | Note |
|---|---|---|---|---|
| `rec.heading` | Recipe record ho rahi hai | Recording a recipe | रेसिपी रिकॉर्ड हो रही है | |
| `rec.listening` | Sun rahe hain | Listening | सुन रहे हैं | in `mock.js` |
| `rec.paused` | Ruka hua · abhi nahi sun rahe | Paused · not listening | रुका हुआ · अभी नहीं सुन रहे | in `mock.js` |
| `rec.elapsed_label` | Recording ka samay | Recording time | रिकॉर्डिंग का समय | |
| `rec.pause` | Roko | Pause | रोकें | Hinglish uses the informal "Roko"; Devanagari uses the polite form like the other buttons. Mridul to choose |
| `rec.resume` | Phir se suno | Resume | फिर से सुनें | Same register note |
| `rec.stop` | Band karke save karein | Stop and save | बंद करके सहेजें | |
| `rec.opening_prompt` | Aaj kya bana rahe hain? | What are you cooking today? | आज क्या बना रहे हैं? | |
| `rec.latest_label` | Abhi suna | Last heard | अभी सुना | |
| `rec.catching_up` | Sun rahe hain · {n} baatein samajh rahe hain | Still listening · processing {n} phrases | सुन रहे हैं · {n} बातें समझ रहे हैं | |
| `rec.pending` | Abhi joda nahi | Not added yet | अभी जोड़ा नहीं | |
| `rec.gap` | Yahan awaaz chhoot gayi ({from}–{to}). Zaroori ho toh dobara bolein. | Audio missed ({from}–{to}). Please repeat it if it mattered. | यहाँ आवाज़ छूट गई ({from}–{to})। ज़रूरी हो तो दोबारा बोलें। | |
| `rec.mic_lost` | Mic ruk gaya. Recording {time} par band hui. Jo pehle suna, woh save hai. | Microphone disconnected. Recording stopped at {time}. Everything heard before that is kept. | माइक रुक गया। रिकॉर्डिंग {time} पर बंद हुई। जो पहले सुना, वह सहेजा गया है। | in `mock.js` |
| `rec.stopping` | Band kar rahe hain · {n} baatein baaki | Stopping · finishing {n} phrases | बंद कर रहे हैं · {n} बातें बाक़ी | in `mock.js` |
| `rec.stop_incomplete` | {n} baatein process nahi ho paayin. | {n} phrases could not be processed. | {n} बातें प्रोसेस नहीं हो पाईं। | in `mock.js` |
| `rec.save_incomplete` | Adhoori recipe save karein | Save as incomplete | अधूरी सहेजें | |
| `rec.card_heading` | Ab tak ki recipe | Recipe so far | अब तक की रेसिपी | |
| `recipe.corrected_badge` | Sudhaara gaya | Corrected | सुधारा गया | |
| `recipe.unchanged` | Badla nahi | Unchanged | बदला नहीं | |
| `recipe.not_specified` | Bataya nahi | Not specified | नहीं बताया | |
| `rec.cue_added` | Nishani judi | Cue added | संकेत जुड़ा | |

### Question card
| Key | Hinglish (current) | English (current, unchanged) | Devanagari (proposed) | Note |
|---|---|---|---|---|
| `q.label` | Ek sawaal | One question | एक सवाल | |
| `q.milk_cue` | Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi? | Before adding the milk, how did you know the carrots were ready? | दूध डालने से पहले कैसे पता चला कि गाजर तैयार थी? | **TEAM-FREEZE wording** (Q-C2). Same words, other script only. Needs explicit approval |
| `q.answer_hint` | Bas bol dijiye, hum sun rahe hain. | Just say it out loud. Still listening. | बस बोल दीजिए, हम सुन रहे हैं। | |
| `q.skip` | Chhod dein | Skip | छोड़ें | |
| `q.attach_prompt` | Kya ise "{step}" se jodein? | Attach this to “{step}”? | क्या इसे “{step}” से जोड़ें? | |
| `q.confirm` | Haan, jodein | Yes, attach | हाँ, जोड़ें | |
| `q.which_ghee` | Shuru wala ghee ya baad wala? | The first ghee or the later one? | शुरू वाला घी या बाद वाला? | in `mock.js` |
| `q.ghee_first` / `q.ghee_later` | Shuru wala / Baad wala | The first one / The later one | शुरू वाला / बाद वाला | in `mock.js` |
| `q.dahi_or_dhai` | Dhai chamach ghee, ya dahi? | Two and a half spoons of ghee, or yogurt (dahi)? | ढाई चम्मच घी, या दही? | in `mock.js`. In Devanagari "ढाई" and "दही" look clearly different, which helps this question |
| `q.dhai_ghee` / `q.dahi` | Dhai chamach ghee / Dahi | 2½ chamach ghee / Dahi (yogurt) | ढाई चम्मच घी / दही | in `mock.js` |
| `q.skipped` | Theek hai, ise khula chhod diya. Dobara nahi poochenge. | Okay, left open. We won't ask again. | ठीक है, इसे खुला छोड़ दिया। दोबारा नहीं पूछेंगे। | |

### Recipe (family screen)
| Key | Hinglish (current) | English (current, unchanged) | Devanagari (proposed) | Note |
|---|---|---|---|---|
| `nav.back` | Wapas recipes par | Back to recipes | रेसिपियों पर लौटें | |
| `recipe.ingredients_heading` | Samaan | Ingredients | सामग्री | "सामग्री" is the usual recipe word; a literal "सामान" is possible. Reviewer to choose |
| `recipe.steps_heading` | Vidhi | Method | बनाने की विधि | |
| `recipe.needs_confirmation` | Pakka nahi | Needs confirmation | पुष्टि करें | |
| `recipe.cue_label` | Kaise pata chale | How to tell it's ready | कैसे पता चले | |
| `recipe.play_cue` | Unki awaaz mein sunein | Play the cook's words | उनकी आवाज़ में सुनें | |
| `recipe.history_heading` | Badlav | Changes | बदलाव | |
| `recipe.original_words` | Asli shabd | Original words | मूल शब्द | |
| `recipe.open_items_heading` | Abhi pata nahi | Still unknown | अभी पता नहीं | |
| `recipe.details_toggle` | Yeh kaise tay hua | How this was decided | यह कैसे तय हुआ | |
| `recipe.text_only` | Sirf text save hua | Saved as text only | सिर्फ़ लिखे शब्द सहेजे गए | Mock shows the English today (§ 4) |
| `recipe.clip_unavailable` | Clip nahi mili | Voice clip unavailable | आवाज़ उपलब्ध नहीं | Mock shows the English today (§ 4) |
| `recipe.playing` | Chal raha hai | Playing | चल रहा है | Mock shows the English today (§ 4) |

## 4. Group B: product copy with no Hindi at all today

These show in **English even in हिंदी mode**. Each needs a Hinglish line in `copy.md` as well as the Devanagari below.

| Key (proposed where new) | English (current, unchanged) | Devanagari (proposed) | Where | Note |
|---|---|---|---|---|
| `nav.skip` | Skip to main content | मुख्य भाग पर जाएँ | Skip link | |
| `nav.saved` / `home.recent_heading` | Saved recipes | सहेजी गई रेसिपियाँ | Sidebar, Home heading | Hinglish is also English today |
| `nav.recipe` | Recipe | रेसिपी | Sidebar | |
| `settings.heading` | Settings | सेटिंग्स | Sidebar | Dropped in v5 (§ 11) |
| `mode.mock_banner` | Design mock · sample data, not a live result | डिज़ाइन मॉक · नमूना डेटा, असली नतीजा नहीं | Top bar, voice panel | Honest-mode label (copy rule 5) |
| `home.status_saved` | Saved · {date} | सहेजी गई · {date} | Home row | Date as "20 दिसंबर 2026" |
| `home.sample` (new) | Sample | नमूना | Home row, recipe tag | |
| `home.delete` | Delete | मिटाएँ | Home row | |
| `home.delete_label` (new, accessible name) | Delete {title} | “{title}” मिटाएँ | Home row button | |
| `recipe.text_only` | Saved as text only | सिर्फ़ लिखे शब्द सहेजे गए | Recipe, `#cue-state` | Set by `mock.js` (English) |
| `recipe.clip_unavailable` | Voice clip unavailable | आवाज़ उपलब्ध नहीं | Recipe, `#cue-state` | Set by `mock.js` |
| `recipe.playing` + mock note | Playing (mock) | चल रहा है (मॉक) | Recipe, `#cue-state` | Set by `mock.js` |
| `recipe.mock_no_audio` (mock only) | Mock: no audio in this design mock | मॉक: इस डिज़ाइन मॉक में कोई ऑडियो नहीं | Recipe | Mock-only line |
| `recipe.open_item` (pattern) | Milk amount: Not specified | दूध की मात्रा: नहीं बताया | Still unknown | |
| `recipe.open_question` (new) | Question left open: {question} | खुला छोड़ा गया सवाल: {question} | Incomplete recipe | |
| `recipe.open_cue` (new) | Cue before milk: Needs confirmation | दूध से पहले का संकेत: पुष्टि करें | Incomplete recipe | |
| `recipe.decided_agent` | Proposed by the Strands agent (local model), then checked by Miraaz rules | Strands एजेंट (लोकल मॉडल) ने सुझाया, फिर Miraaz के नियमों ने जाँचा | How this was decided | Use only if the build really did this (rule 8) |
| `recipe.decided_rules` | Decided by Miraaz rules, no model | Miraaz के नियमों से तय हुआ, कोई मॉडल नहीं | How this was decided | |
| (detail line prefixes) | Ghee 2 → 2½ chamach: · Ghee added, carrots, milk and the cue: | घी 2 → 2½ चम्मच: · घी डालना, गाजर, दूध और संकेत: | How this was decided | |
| `recipe.mock_sample_note` (mock only) | Sample values in the mock; the real build shows what actually decided each change. | मॉक में नमूना मान हैं; असली बिल्ड में दिखेगा कि हर बदलाव असल में किसने तय किया। | How this was decided | Mock-only line |
| (ingredient gloss) | (carrots), (milk) | — | Recipe ingredients | Copy rule 3 adds an English gloss on the family screen. In Devanagari mode the gloss can be dropped: "गाजर", "दूध" |
| `nav.collapse` / `nav.expand` | Collapse sidebar / Expand sidebar | साइडबार छोटा करें / साइडबार बड़ा करें | Accessible names | |
| `nav.open_menu` / `nav.close_menu` | Open menu / Close menu | मेन्यू खोलें / मेन्यू बंद करें | Accessible names | |
| `nav.main_label` (new) | Main | मुख्य | Navigation landmark name | |
| `mock.testing_label` | Testing controls (design mock only) | जाँच के बटन (सिर्फ़ डिज़ाइन नमूना) | Testing landmark | v5: translated (§ 12) |

## 5. Group C: screen-reader announcements (all English today, set in `mock.js`)

| Key | English (current, unchanged) | Devanagari (proposed) |
|---|---|---|
| `rec.listening` | Listening | सुन रहे हैं |
| `rec.title_set` | Recipe: {dish} | रेसिपी: {dish} |
| `live.step_added` | Added: ghee, 2 chamach | जोड़ा गया: घी, 2 चम्मच |
| `live.step_added` | Added: carrots, bhuno | जोड़ा गया: गाजर, भूनो |
| `live.corrected` | Changed ghee from 2 to 2 and a half chamach | घी 2 से ढाई चम्मच किया गया |
| `live.step_added` | Added: milk, not specified | जोड़ा गया: दूध, मात्रा: नहीं बताया |
| `live.question` | Question: {text} | सवाल: {text} |
| `q.attach_prompt` | Attach this to milk? | क्या इसे “दूध” से जोड़ें? |
| `live.cue_attached` | Cue added before milk | दूध से पहले संकेत जोड़ा गया |
| `live.saved` | Recipe saved | रेसिपी सहेजी गई |
| `rec.paused` | Paused · not listening | रुका हुआ · अभी नहीं सुन रहे |
| `rec.pending` | Not added yet | अभी जोड़ा नहीं |
| `rec.gap` | Audio missed (00:44–00:47). Please repeat it if it mattered. | यहाँ आवाज़ छूट गई (00:44–00:47)। ज़रूरी हो तो दोबारा बोलें। |
| `rec.stopping` | Stopping · finishing 2 phrases | बंद कर रहे हैं · 2 बातें बाक़ी |
| `rec.stop_incomplete` | 2 phrases could not be processed. | 2 बातें प्रोसेस नहीं हो पाईं। |
| `rec.catching_up` | Still listening · processing 2 phrases | सुन रहे हैं · 2 बातें समझ रहे हैं |
| `rec.mic_denied` | Microphone permission was not given, … | माइक की अनुमति नहीं मिली, इसलिए कुछ रिकॉर्ड नहीं हो रहा। ब्राउज़र में माइक की अनुमति दें, या वापस जाएँ। |
| `rec.mic_lost` (alert) | Microphone disconnected. Recording stopped at 00:52. … | माइक रुक गया। रिकॉर्डिंग 00:52 पर बंद हुई। जो पहले सुना, वह सहेजा गया है। |
| `q.skipped` | Okay, left open. We won't ask again. | ठीक है, इसे खुला छोड़ दिया। दोबारा नहीं पूछेंगे। |
| `home.deleted` | Recipe deleted | रेसिपी मिट गई |
| `recipe.clip_unavailable` | Voice clip unavailable | आवाज़ उपलब्ध नहीं |
| `rec.empty_stop` | Nothing was recorded, so nothing was saved. | कुछ रिकॉर्ड नहीं हुआ, इसलिए कुछ सहेजा नहीं गया। |

Screen readers need a Hindi voice to read these well (NVDA and Narrator use the system's Hindi voice; it must be installed). Set `lang="hi"` on the live regions when they carry Devanagari.

## 6. Group D: the cook's own words (policy decision, not a translation)

*Superseded in the mock by § 12 (Sachi's decision, 20 Dec 2026).*

Copy rules 3 and 7 say the cook's words are kept as spoken, and quotes are shown verbatim in the script speech recognition produced. So Devanagari here is **transliteration of the same words, not translation**. It should be shown only if (a) speech recognition outputs Devanagari, or (b) Mridul approves transliterating for display. The Devanagari below is for reference only.

| Text today (Roman, as recognised) | Devanagari transliteration (reference only) |
|---|---|
| Gajar ka halwa (dish name) | गाजर का हलवा |
| ghee · gajar · doodh · chamach · bhuno | घी · गाजर · दूध · चम्मच · भूनो |
| Aaj gajar ka halwa bana rahe hain. | आज गाजर का हलवा बना रहे हैं। |
| Do chamach ghee daala. | दो चम्मच घी डाला। |
| Ab gajar daal ke bhuno. | अब गाजर डाल के भूनो। |
| Jo ghee pehle daala tha, woh do nahi, dhai chamach tha. | जो घी पहले डाला था, वो दो नहीं, ढाई चम्मच था। |
| Ab doodh daalo. | अब दूध डालो। |
| Chamach se beech mein raasta banao, agar paani wapas na aaye, tab doodh daalo. | चम्मच से बीच में रास्ता बनाओ, अगर पानी वापस न आए, तब दूध डालो। |

Recommendation: keep the "Original words" quote in its recognised script always (it is evidence), even in Devanagari mode.

## 7. Decisions needed before wiring (for Mridul)

| # | Question | Suggested default |
|---|---|---|
| D1 | Show Devanagari at all (Q-C1)? | Yes, as an option, if a native reader checks this file |
| D2 | Three choices (English · Hinglish · हिंदी) or replace Hinglish with Devanagari? | Three choices: the cook speaks Hinglish, the family may prefer either |
| D3 | Transliterate the cook's words for display (§ 6)? | No; keep quotes verbatim |
| D4 | Add the missing encryption sentence to the Hinglish retention line (Q-C4)? | Yes, so all three languages say the same |
| D5 | Polite or informal for Pause/Resume? | Polite (रोकें / फिर से सुनें), matching the other buttons |
| D6 | "सामग्री" or "सामान" for Ingredients? | सामग्री |

**Outcome (Sachi, 20 Dec 2026):** D1 yes. D2 **replace** Hinglish with Devanagari: two choices, English and हिंदी. D3 no, quotes verbatim. D4 yes (in the Devanagari; Hinglish is no longer shown). D5 polite. D6 सामग्री.

## 8. To wire this into the mock later (original plan; superseded by § 9)

- Add a third language value (`data-ui-lang="hi-Deva"`) and a third span per string, `lang="hi"`, in `index.html`.
- `mock.js` needs changes for its 5 tables and the announcements, plus `setBi()` filling a third span. This is outside Phase 1's "mock.js unchanged" rule, so it waits for approval.
- The font stack already includes Nirmala UI and Noto Devanagari faces; no download needed.
- Re-run the contrast audit: Devanagari letters have more detail, so check the smallest text (12–13 px) for legibility.

## 9. As implemented in the mock (20 Dec 2026)

Two languages, not three: `data-ui-lang` stays `hi` | `en`, so saved choices keep working; the `.hi` span now holds Devanagari with `lang="hi"`. `mock.js` fills the same two spans and announces in the chosen language (`announce([hi, en])`, live region `lang` set). `<html lang>` follows the choice.

**Used as written in §§ 3–5**, with these choices and additions:

| Key | Devanagari used | Why |
|---|---|---|
| `consent.clips_yes` | हाँ, आवाज़ भी रखें, ताकि परिवार आपके अपने शब्द सुन सके | The fuller form, so the Hindi says what the English says |
| `consent.clips_text_only` | सिर्फ़ लिखे शब्द: रेसिपी रहेगी, आवाज़ नहीं रखी जाएगी | Same reason |
| `lang.hi_sub` (English side) | In Devanagari script | The old "In Roman script (Hinglish)" would be false. The only English-mode text change |
| Mock-only announcement (new) | जवाब नोट किया गया (मॉक: कोई बदलाव नहीं किया गया) | "Answer noted (mock: no change applied)" was missing from § 5 |
| Accessible names (new) | साइडबार छोटा करें / साइडबार बड़ा करें · मेन्यू खोलें / मेन्यू बंद करें · “Gajar ka halwa” मिटाएँ · मुख्य | Set by `ui.js` in the chosen language |
| Ingredient gloss | English "(carrots)", "(milk)" hidden in हिंदी mode | § 4 note; the cook's word stays, no Hindi gloss added |

**Kept as spoken (D3; superseded by § 12):** dish name, ingredient words, the 7 spoken lines, the quotes. They keep `lang="hi-Latn"`. Interface sentences that mention ingredients (announcements, "How this was decided") use Hindi words (घी, गाजर, दूध, चम्मच), as the English sentences use "milk" and "carrots".

**Still English, by design:** the testing card ("Testing only"); brand names Miraaz and Strands (`lang="en"`); the language name "English".

**Needs the native check:** everything in §§ 3–5 plus the new rows above.

## 10. D3: one vocabulary with the app (20 Dec 2026)

Mridul approved D3: the mock uses the real app's Hindi words (`web/locale.js`, `web/recipe-terms.json`). Only the हिंदी mode changed. English, the cook's words, layout and behaviour are unchanged. All 40 changed strings are in `web/mock/`, and the tables above now show the new wording.

| Concept | Mock before | Now (the app's word) | App string |
|---|---|---|---|
| Save | सेव करें, सेव की गई | सहेजें, सहेजी गई | `save`, `saved`, `savePartial` |
| Delete a recipe | डिलीट करें | मिटाएँ; रेसिपी मिट गई | `Delete`, `Delete this recipe?`, `Recipe deleted.` |
| Voice clips | क्लिप | आवाज़ (आवाज़ भी रखें, आवाज़ उपलब्ध नहीं) | `Keep voice clips?`, `Clip unavailable` |
| Text only | सिर्फ़ टेक्स्ट | सिर्फ़ लिखे शब्द | `Keep text only…` |
| Not specified | बताया नहीं | नहीं बताया | `unknown` |
| Cue | निशानी | संकेत | `Attach this cue?` |
| Needs confirmation | पक्का नहीं | पुष्टि करें | `Needs confirmation` |
| Original words | असली शब्द | मूल शब्द | `Correction history & sources` |
| Method | विधि | बनाने की विधि | `method` |
| Cancel (consent) | रहने दें | रद्द करें | `Cancel` |
| Skip (question) | छोड़ दें | छोड़ें | `Skip` |
| Skip link | मुख्य हिस्से पर जाएँ | मुख्य भाग पर जाएँ | `Skip to content` |
| Back to recipes | वापस रेसिपी पर | रेसिपियों पर लौटें | `Back to recipe` (pattern) |

**Kept on purpose:**
- "Keep it" in the delete dialog stays रहने दें; the app has no matching button.
- प्रोसेस stays, because the app has no single word for "not processed".
- The app uses हटाएँ for *removing* a step or photo and मिटाएँ for *deleting* a recipe. The mock only deletes recipes, so it uses मिटाएँ.

**Checks after the change:** language test 9 / 9; behaviour 26 / 26; UI 41 / 41; contrast and target audit clean in 8 of 8 runs (reduced motion; lowest contrast 5.27 light, 6.95 dark; no targets under 44 px; no overflow); `html-validate` and `node --check` OK; no Devanagari spelling variants.

## 11. v5 top bar (20 Dec 2026)

The language switch moved from the sidebar's Settings card to the top bar, next to a new light/dark theme toggle.

| Key | English | Devanagari | Where | Note |
|---|---|---|---|---|
| `settings.language` | Language | भाषा | Top-bar switch, accessible group name | Unchanged text, new place |
| `theme.dark` (new) | Dark theme | गहरी थीम | Theme toggle, accessible name and tooltip | **Proposed; for the native reader.** Alternative: डार्क थीम (the loanword many phones use) |
| `settings.heading` | Settings | — | — | No longer shown |

**Checks after the change:** behaviour 26 / 26; UI 41 / 41; contrast and target audit clean in 8 of 8 runs (lowest contrast 5.35 light, 7.13 dark; no targets under 44 px; no overflow at 360 px); keyboard walk 81 / 81 with 0 problems; Hindi-mode language checks pass. The English-mode comparison with the committed mock differs only where intended (no "Settings" text; two new accessible names).

## 12. v5 strict language: no Hinglish in either mode (Sachi's decision, 20 Dec 2026)

Sachi asked that every section be fully English in English mode and fully Devanagari Hindi in हिंदी mode, with no Hinglish. This replaces copy rules 3 and 7 and § 6 **in the mock only**; the real app (`web/`) still keeps "Gajar ka halwa" and "chamach" in English mode. Hindi dish and ingredient words follow the app's `web/recipe-terms.json`.

| Was (both modes) | हिंदी | English |
|---|---|---|
| Miraaz (brand) | मिराज़ (as `web/locale.js`) | Miraaz |
| Gajar ka halwa | गाजर का हलवा | Carrot halwa |
| ghee · 2 chamach | घी · 2 चम्मच | Ghee · 2 spoons |
| gajar (carrots) · bhuno | गाजर · भूनें | Carrots · roast |
| doodh (milk) | दूध | Milk |
| Aaj gajar ka halwa bana rahe hain. | आज गाजर का हलवा बना रहे हैं। | Today we’re making carrot halwa. |
| Do chamach ghee daala. | दो चम्मच घी डाला। | I added two spoons of ghee. |
| Ab gajar daal ke bhuno. | अब गाजर डाल के भूनो। | Now add the carrots and roast them. |
| Jo ghee pehle daala tha, woh do nahi, dhai chamach tha. | जो घी पहले डाला था, वो दो नहीं, ढाई चम्मच था। | The ghee I added earlier wasn’t two spoons, it was two and a half. |
| Ab doodh daalo. | अब दूध डालो। | Now add the milk. |
| Chamach se beech mein raasta banao, agar paani wapas na aaye, tab doodh daalo. | चम्मच से बीच में रास्ता बनाओ, अगर पानी वापस न आए, तब दूध डालो। | Draw a line through the middle with a spoon. If the liquid doesn’t flow back, add the milk. |
| 2½ chamach ghee / Dahi (yogurt) | ढाई चम्मच घी / दही | 2½ spoons of ghee / Yogurt |
| Original words: | मूल शब्द: | What the cook said (translated): |
| Strands agent | स्ट्रैंड्स एजेंट | Strands agent |
| Testing card (all labels, 27 state names, "Testing only" chip, "Current:") | Hindi, e.g. पिछली स्थिति, अगली स्थिति, अभी:, सिर्फ़ जाँच के लिए | unchanged |

**Plainer Hindi** instead of English words in Devanagari:

| Was | Now |
|---|---|
| डिज़ाइन मॉक · नमूना डेटा, असली नतीजा नहीं | डिज़ाइन का नमूना · उदाहरण की जानकारी, असली नतीजा नहीं |
| 2 बातें प्रोसेस नहीं हो पाईं / नहीं हुईं | 2 बातें समझी नहीं जा सकीं |
| मॉक: इस डिज़ाइन मॉक में कोई ऑडियो नहीं | नमूना: इस डिज़ाइन नमूने में आवाज़ नहीं चलती |
| चल रहा है (मॉक) | चल रहा है (नमूना) |
| जवाब नोट किया गया (मॉक: …) | जवाब दर्ज किया गया (नमूना: …) |
| मॉक में नमूना मान हैं; असली बिल्ड में … | इस नमूने में उदाहरण के मान हैं; असली ऐप में … |
| (लोकल मॉडल) | (इसी लैपटॉप पर चलने वाले मॉडल) |
| साइडबार छोटा करें / बड़ा करें | किनारे का मेन्यू छोटा करें / बड़ा करें |
| Page title: Miraaz design mock | मिराज़ · डिज़ाइन का नमूना |

**Kept on purpose:** common loanwords that everyday Hindi and the app already use (रेसिपी, रिकॉर्ड, माइक, लैपटॉप, ब्राउज़र, मेन्यू, ऐप, थीम, एजेंट, मॉडल, एन्क्रिप्ट); the language names "English" and "हिंदी" on the switch and cards, so a person in the wrong mode can still find their language; state codes S0–S9 and numbers.

**Checks:** strict per-language test (all 27 states and 10 interactions, both modes): 0 strings in the wrong script or `lang` across 5,946 text nodes and 814 accessible names, tooltips, page title and announcements. Behaviour 26 / 26; UI 41 / 41; contrast and target audit 8 / 8 clean; keyboard walk passes; `html-validate` OK. **For the native reader:** § 12 strings, especially the spoken lines and the testing-card labels.
