# T15 usability script: outsider check

Owner: Sachi (T15). Final version 20 Dec 2026, 12:30 IST, matched to the app on `main` `cbbfb3c`. **Not run. Nobody has been recruited.** Mridul gave the go-ahead (relayed 20 Dec). A session still needs the participant's consent (§ 2), the live mic run (T10), and a native-reader check if it is run in Hindi.

| | |
|---|---|
| Task | T15 in `TEAM.md`: an outsider usability check, with someone who has not seen the app |
| Runs after | T10 seven-line mic run. Gate 5 (13:30) needs the notes |
| Who | One adult who has never seen Miraaz and is not on the team. Ideally someone who cooks, or who would record a parent's recipe |
| Where | The demo laptop (HP Victus), app running and warm |
| Time | About 15 minutes: 2 intro, 9 tasks (8 + 1 optional), 4 for 6 questions |
| Output | A filled copy of `docs/qa/usability-notes.md`; its top 3 issues go to T16 |
| Before running | Mridul's go-ahead: **given**. His sample recipe saved on the demo laptop. Hindi lines checked by a native reader (`docs/qa/hindi-review-sheet.md`; request in `docs/qa/native-review-request.md`) if the session is in Hindi; an English session needs no review |

## 1. Goal

Find where a first-time user **hesitates, misreads or gets stuck** on the core path:
1. choosing consent;
2. knowing it is listening;
3. seeing a correction;
4. answering the cue question;
5. finishing and saving;
6. finding history;
7. understanding "Not specified";
8. playing the cook's voice.

This is not a test of the person, and not a speech-recognition test (that is T14).

## 2. Privacy and data

- **No recording of the participant:** no video, photos or screen recording.
- **No names in the notes.** Use the code P1; no age, job or other identifying details.
- **No personal audio kept.** In Part 1 the participant chooses **text only**, so the app discards the audio after processing. They read **scripted demo lines** from a card, never their own family's recipe. Part 2 uses a recipe **Mridul recorded himself**.
- **Delete the participant's Part 1 recipe** afterwards with the app's Delete, and tick it in the notes.
- **Verbal consent** with the intro in § 4. Record only "consent: yes". If the answer is no, stop.

## 3. Before they arrive

- [x] Mridul's go-ahead (relayed 20 Dec).
- [ ] Hindi lines reviewed, if the session is in Hindi.
- [ ] App running and warm (T27 warm-up). Live mic tested with one line.
- [ ] Mridul's sample recipe ("Gajar ka halwa", with his own voice clips) saved and visible in the recipe list.
- [ ] Browser at the app's start screen, zoom 100 %, no other recipe open.
- [ ] Script card printed or on a phone (§ 5), in the participant's language.
- [ ] A copy of `usability-notes.md` and a timer.
- [ ] The observer has read § 6.

## 4. Intro (read as written)

**English**
> "Thank you for helping. This tests the app, not you; there are no wrong answers. Wherever something is confusing, that is exactly what we need to know.
> Please keep saying out loud what you are looking for and what you expect to happen.
> Nothing about the app will be explained along the way. We can stop whenever you like.
> Notes will be written, but you won't be recorded and your name won't be written down. The lines on the card are from a sample recipe. Is that okay?"

**हिंदी** (gender-neutral: every verb is an imperative, a passive or agrees with a noun, never with the speaker or the listener)
> "मदद के लिए धन्यवाद। यह ऐप की जाँच है, आपकी नहीं; कोई जवाब ग़लत नहीं है। जहाँ भी उलझन हो, वही जानना सबसे ज़रूरी है।
> कृपया बोलकर बताते रहिए कि आपकी तलाश क्या है और आपको क्या होने की उम्मीद है।
> बीच में ऐप के बारे में कुछ नहीं बताया जाएगा। आपके कहने पर किसी भी समय रोका जा सकता है।
> नोट्स लिखे जाएँगे, पर आपको रिकॉर्ड नहीं किया जाएगा और आपका नाम नहीं लिखा जाएगा। कार्ड पर दी गई लाइनें एक नमूना रेसिपी की हैं। क्या यह ठीक है?"

**Language.** Ask which language they want the app in; don't set it yourself, and note whether they find the switch. The app offers English, हिंदी and اردو (D-028). This script exists in English and Hindi only; for an Urdu speaker, ask Mridul before running.

## 5. Tasks

Read each task **exactly as written**, one at a time. The words describe goals, never buttons or screen names.

### Part 1: record (the participant's own session, text only)

| # | English | हिंदी | Success | Watch for |
|---|---|---|---|---|
| U1 | "Imagine it's time to cook gajar ka halwa and you want the app to write the recipe down. Get it ready to listen. Please choose **not** to keep voice clips this time." | "मान लीजिए, गाजर का हलवा बनाने का समय है और ऐप से रेसिपी लिखवानी है। ऐप को सुनने के लिए तैयार कीजिए। इस बार आवाज़ की क्लिप **न** रखने का विकल्प चुनिए।" | Chooses text only and the live mic; starts | Reads the consent choice? Understands "clips"? Hesitates over the input choice? |
| U2 | "Now read lines 1 to 4 on the card aloud, one at a time, as if you were cooking." | "अब कार्ड की लाइन 1 से 4 तक, एक-एक करके, ज़ोर से पढ़िए, जैसे खाना बनाते समय बोला जाता है।" | Speaks; steps appear | Knows it is listening? Waits for the screen or looks for a button? Notices ghee change to 2½? |
| U3 | "Tell me how much ghee the recipe has now, and how you can tell." | "बताइए, अभी रेसिपी में कितना घी है, और यह कैसे पता चला।" | Says 2½ and points at it | Notices a correction happened? Finds the earlier value? |
| U4 | "Read line 5 on the card." Then wait silently | "कार्ड की लाइन 5 पढ़िए।" | Notices the app's question about the carrots; answers with line 6, or says what they would answer | Seconds until they notice the question. Understands it? Answers by speaking, or with Confirm or Skip? |
| U5 | "Cooking is done. Finish the recording and keep the recipe." | "खाना बन गया। रिकॉर्डिंग पूरी कीजिए और रेसिपी को रख लीजिए।" | Finishes, reviews, saves | Finds Finish? Realises saving is a separate step? Worried about losing data? |

**Script card** (show the participant's language; these are the frozen demo lines):

1. Aaj gajar ka halwa bana rahe hain. / आज गाजर का हलवा बना रहे हैं।
2. Do chamach ghee daala. / दो चम्मच घी डाला।
3. Ab gajar daal ke bhuno. / अब गाजर डाल के भूनो।
4. Jo ghee pehle daala tha, woh do nahi, dhai chamach tha. / जो घी पहले डाला था, वो दो नहीं, ढाई चम्मच था।
5. Ab doodh daalo. / अब दूध डालो।
6. *(Only if the app asks a question)* Chamach se beech mein raasta banao; agar paani wapas na aaye, tab doodh daalo. / चम्मच से बीच में रास्ता बनाओ; अगर पानी वापस न आए, तब दूध डालो।

### Part 2: find and play (Mridul's sample recipe)

| # | English | हिंदी | Success | Watch for |
|---|---|---|---|---|
| U6 | "A family member kept a recipe called Gajar ka halwa here earlier. Open it." | "परिवार के किसी सदस्य ने पहले यहाँ 'गाजर का हलवा' नाम की रेसिपी रखी थी। उसे खोलिए।" | Finds the recipe list; opens it | Finds the list? Confuses it with their own recipe? |
| U7 | "How much milk does this recipe say to add?" | "इस रेसिपी के हिसाब से कितना दूध डालना है?" | Says it isn't specified or isn't known | Understands "Not specified" (नहीं बताया)? Thinks it is a bug? |
| U8 | "Find the part that says how the cook knew the carrots were ready, and listen to it in the cook's own voice." | "रेसिपी में वह हिस्सा ढूँढिए जहाँ बताया गया है कि गाजर तैयार होने का पता कैसे चला, और उसे उसी आवाज़ में सुनिए।" | Finds the cue; plays the clip | Finds Play voice? Understands it is the cook's own voice? |
| U9 *(optional)* | "Find out how the app decided the ghee amount should change." | "पता कीजिए कि ऐप ने घी की मात्रा बदलने का फ़ैसला कैसे किया।" | Opens "How Miraaz decided" | Finds it? Understands agent versus rules? |

At the end, delete the participant's Part 1 recipe (not Mridul's) and tick it in the notes.

## 6. Observer rules

| Situation | Do | Say (English / हिंदी) |
|---|---|---|
| They ask "What do I do?" | Don't help or hint; no pointing, no nodding at the right button | "What would you try?" / "अब क्या करके देखना है?" |
| They seem unsure | Prompt them to think aloud | "What do you expect that to do?" / "इससे क्या होने की उम्मीद है?" |
| Stuck for **60 seconds** | Ask once | "What are you looking for?" / "किस चीज़ की तलाश है?" |
| Stuck for **2 minutes** | Give the smallest possible hint, mark the task **assisted**, move on | — |
| The app fails (crash, nothing recognised) | Note an **app failure**, not a usability finding; go to the next task | — |

Write down what they **say** and **do**, not what you think they meant. Short quotes only if they contain nothing personal.

## 7. Questions afterwards

| # | English | हिंदी |
|---|---|---|
| Q1 | "In your own words, what does this app do?" | "अपने शब्दों में बताइए, यह ऐप क्या करता है?" |
| Q2 | "What did the app do when the ghee was corrected from do to dhai?" | "जब घी 'दो नहीं, ढाई' बताया गया, तब ऐप ने क्या किया?" |
| Q3 | "What does 'Not specified' mean to you?" | "'नहीं बताया' का आपके लिए क्या मतलब है?" |
| Q4 | "Was there a moment when it wasn't clear what was happening? Which one?" | "क्या कोई पल ऐसा था जब साफ़ नहीं था कि क्या हो रहा है? कौन-सा?" |
| Q5 | "Would you trust it to keep an elder's recipe? Why or why not?" | "किसी बड़े-बुज़ुर्ग की रेसिपी सँभालने के लिए क्या इस ऐप पर आपका भरोसा बनेगा? क्यों या क्यों नहीं?" |
| Q6 | "One thing you would change or rename?" | "कोई एक चीज़ जिसे आप बदलना या नया नाम देना चाहें?" |

## 8. After the session

1. Fill in `usability-notes.md` straight away, with a severity for each issue:
   - **blocker:** could not finish the core path;
   - **major:** finished, but with real confusion or a wrong belief;
   - **minor:** small hesitation.
2. Post the **top 3 issues** in the team chat for T16, with task IDs.
3. Don't change the app yourself. Copy changes go through T11 review with Mridul.
