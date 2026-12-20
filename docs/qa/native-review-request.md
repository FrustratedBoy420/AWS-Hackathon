# Request: native Hindi reader check

Sachi, 20 Dec 2026. Mridul approved getting a native-reader check. **No reviewer has been asked or found yet.** Sachi chooses and asks the reviewer; nothing here was sent.

## What to send

A message Sachi can copy (English or Hindi):

> Hi! Could you check some short Hindi lines for a cooking app our team is building for a hackathon? It takes about 30–40 minutes. We want natural, polite Hindi in Devanagari, the kind a family would use, and the same words for "you" whoever is reading or listening. Please mark any line that sounds odd, too formal, or unclear, and suggest a better one. No personal details are needed; your initials are enough.

> नमस्ते! हमारी टीम एक हैकाथॉन के लिए खाना बनाने वाला ऐप बना रही है। क्या आप कुछ छोटी हिंदी पंक्तियाँ देख सकते हैं? लगभग 30–40 मिनट लगेंगे। हमें घर जैसी, आदर वाली, सहज हिंदी चाहिए। जो पंक्ति अटपटी, बहुत औपचारिक या अस्पष्ट लगे, उस पर निशान लगाएँ और बेहतर पंक्ति सुझाएँ। कोई निजी जानकारी नहीं चाहिए, सिर्फ़ आपके नाम के पहले अक्षर काफ़ी हैं।

## What they check

| Part | File | Lines | Priority |
|---|---|---|---|
| A. T15 usability script: intro, tasks, prompts, questions, script card | `docs/qa/hindi-review-sheet.md` | 33 | **First**: needed before a session in Hindi |
| B. Mock interface copy (Phase 1, updated for D3 and v5) | `docs/design/copy-hi-devanagari.md` §§ 3–5, § 10, § 11 and § 12 | about 160 | Second: needed to finish T11 |

**For part B, ask the reviewer to look closely at:**
- the D3 words, taken from the real app: सहेजें, मिटाएँ, आवाज़, लिखे शब्द, नहीं बताया, संकेत, पुष्टि करें;
- the consent and privacy lines, where the meaning must stay exact;
- the screen-reader announcements in § 5.

**The cook's own words are not part of the check.** These are the Roman-script Hinglish lines, such as "Do chamach ghee daala."; they stay exactly as spoken.

## Easiest way to share

Send the two Markdown files, or a PDF of them. No app access is needed. Nothing personal is in them: no recordings and no names.

## Recording the result

- The reviewer fills in the "Reviewer" column of `hindi-review-sheet.md` (part A), plus a short list of changes for part B.
- Sachi applies the changes:
  - part A in `docs/qa/usability-script.md`;
  - part B in `web/mock/` and `docs/design/copy-hi-devanagari.md`, then reruns the language test.
- Log it here:

| Date | Reviewer (initials only) | Part | Result | Applied by Sachi |
|---|---|---|---|---|
| | | A | | |
| | | B | | |
