// Interface copy only. Never translate or rewrite evidence, model data or user-entered names.
const copy = {
  written: ["Written recipe", "लिखी हुई रेसिपी", "اپنی تحریر"],
  writeNew: ["Write a recipe", "रेसिपी लिखें", "ترکیب لکھیں"],
  writeCopy: ["Edit steps in a copy", "कॉपी में चरण बदलें", "نقل میں مراحل بدلیں"],
  writeHelp: ["Write each step as an instruction. Check any planned steps before saving. Your words stay in the original language. The new draft has no audio or custom photo.", "हर चरण को निर्देश के रूप में लिखें। सहेजने से पहले आगे के चरण जाँचें। आपके शब्द उसी भाषा में रहेंगे। नए मसौदे में ऑडियो या आपकी तस्वीर नहीं होगी।", "ہر مرحلہ ہدایت کے طور پر لکھیں۔ محفوظ کرنے سے پہلے آئندہ کے مراحل دیکھ لیں۔ آپ کے الفاظ اسی زبان میں رہیں گے۔ نئے مسودے میں آواز یا آپ کی تصویر نہیں ہوگی۔"],
  recipeTitle: ["Dish name", "पकवान का नाम", "پکوان کا نام"],
  addStep: ["Add a step", "चरण जोड़ें", "مرحلہ شامل کریں"],
  moveUp: ["Move up", "ऊपर करें", "اوپر کریں"],
  moveDown: ["Move down", "नीचे करें", "نیچے کریں"],
  removeStep: ["Remove", "हटाएँ", "ہٹائیں"],
  reviewDraft: ["Review draft", "मसौदा जाँचें", "مسودہ دیکھیں"],
  unfinished: ["This recipe is incomplete", "यह रेसिपी अधूरी है", "یہ ترکیب نامکمل ہے"],
  ingredientName: ["Ingredient", "सामग्री", "جزو"],
  measure: ["Amount and unit", "मात्रा और इकाई", "مقدار اور اکائی"],
  cueOptional: ["What to look for first (optional)", "पहले क्या देखें (वैकल्पिक)", "پہلے کیا دیکھیں (اختیاری)"],
  needIngredient: ["Enter an ingredient for this amount.", "इस मात्रा के लिए सामग्री लिखें।", "اس مقدار کے لیے جزو لکھیں۔"],
  writeError: ["The draft couldn’t be created. Check the name and instructions and try again.", "मसौदा नहीं बना। नाम और निर्देश जाँचकर फिर कोशिश करें।", "مسودہ نہیں بنا۔ نام اور ہدایات دیکھ کر دوبارہ کوشش کریں۔"],
  findRecipe: ["Find by name", "नाम से ढूँढें", "نام سے تلاش کریں"],
  filterStatus: ["Show", "दिखाएँ", "دکھائیں"],
  allRecipes: ["All recipes", "सभी रेसिपियाँ", "سب ترکیبیں"],
  clearFind: ["Clear", "साफ़ करें", "صاف کریں"],
  noMatches: ["No matching recipes", "कोई रेसिपी नहीं मिली", "کوئی ترکیب نہیں ملی"],
  imported: ["Imported audio", "रिकॉर्डिंग", "ریکارڈنگ"],
  edited: ["Edited text", "संपादित पाठ", "ترمیم شدہ تحریر"],
  editCopy: ["Correct a copy", "कॉपी में सुधारें", "نقل میں ترمیم کریں"],
  copyHelp: ["Fix words or remove unrelated lines. The new recipe uses your text only. The original and its voice clips stay separate.", "गलत शब्द सुधारें या गैरज़रूरी पंक्तियाँ हटाएँ। नई रेसिपी में सिर्फ़ आपका लिखा पाठ होगा। मूल रिकॉर्डिंग और उसकी आवाज़ अलग रहेंगी।", "الفاظ درست کریں یا غیر متعلقہ سطریں ہٹا دیں۔ نئی ترکیب میں صرف آپ کی تحریر ہوگی۔ اصل ترکیب اور آواز الگ رہیں گی۔"],
  editLines: ["One instruction per line", "हर पंक्ति में एक निर्देश", "ہر سطر پر ایک ہدایت"],
  editLimit: ["Enter 1–500 lines with up to 1,000 characters each.", "1 से 500 पंक्तियाँ लिखें। हर पंक्ति में अधिकतम 1,000 अक्षर।", "۱ سے ۵۰۰ سطریں لکھیں۔ ہر سطر میں زیادہ سے زیادہ ۱۰۰۰ حروف۔"],
  makeCopy: ["Create draft", "मसौदा बनाएँ", "مسودہ بنائیں"],
  dishName: ["Dish name (optional)", "पकवान का नाम (वैकल्पिक)", "پکوان کا نام (اختیاری)"],
  noMethod: ["No reliable steps found. Check the transcript and correct a copy.", "चरण साफ़ नहीं मिले। लिखे शब्द जाँचें और कॉपी में सुधारें।", "واضح مراحل نہیں ملے۔ تحریر دیکھیں اور نقل میں ترمیم کریں۔"],
  import: ["Import a recording", "रिकॉर्डिंग से रेसिपी बनाएँ", "ریکارڈنگ سے ترکیب بنائیں"],
  chooseAudio: ["Choose a voice recording you have permission to use", "ऐसी आवाज़ चुनें जिसकी आपको अनुमति है", "ایسی ریکارڈنگ چنیں جس کی آپ کو اجازت ہے"],
  audioHint: ["MP3, M4A, WAV, AAC, Ogg, WebM or FLAC · Audio only · Up to 30 minutes and 64 MiB", "सिर्फ़ ऑडियो · MP3, M4A, WAV, AAC, Ogg, WebM या FLAC · 30 मिनट और 64 MiB तक", "صرف آواز · MP3، M4A، WAV، AAC، Ogg، WebM یا FLAC · 30 منٹ اور 64 MiB تک"],
  spoken: ["Spoken language", "रिकॉर्डिंग की भाषा", "ریکارڈنگ کی زبان"],
  hindiAudio: ["Hindi / Hinglish", "हिंदी / हिंग्लिश", "ہندی / ہنگلش"],
  detect: ["Detect automatically", "अपने आप पहचानें", "خود پہچانیں"],
  sending: ["Sending audio to Miraaz…", "ऑडियो भेज रहे हैं…", "آواز بھیج رہے ہیں…"],
  decode: ["Finding speech…", "आवाज़ ढूँढ रहे हैं…", "آواز تلاش کر رہے ہیں…"],
  transcribe: ["Writing down the recipe…", "रेसिपी लिख रहे हैं…", "ترکیب لکھ رہے ہیں…"],
  stoppingImport: ["Stopping after this phrase…", "इस वाक्य के बाद रुकेंगे…", "اس جملے کے بعد رکیں گے…"],
  importNote: ["You can review the transcript before saving. If you stop now, any processed parts stay in the recipe book for review or deletion.", "सहेजने से पहले लिखे शब्द जाँचें। रोकने पर अब तक का काम रेसिपियों में रहेगा। आप इसे जाँच या मिटा सकते हैं।", "محفوظ کرنے سے پہلے تحریر دیکھیں۔ روکنے پر اب تک کا کام ترکیبوں میں رہے گا۔ آپ اسے دیکھ یا مٹا سکتے ہیں۔"],
  cancelled: ["Import stopped early", "रिकॉर्डिंग बीच में रोकी गई", "ریکارڈنگ بیچ میں روکی گئی"],
  transcript: ["Full transcript", "पूरी बातचीत", "مکمل تحریر"],
  verifyText: ["Check these words against the recording. Speech recognition can miss ingredients or amounts.", "इन शब्दों को रिकॉर्डिंग से मिलाएँ। सामग्री या मात्रा छूट सकती है।", "ان الفاظ کو ریکارڈنگ سے ملائیں۔ اجزا یا مقدار چھوٹ سکتی ہے۔"],
  tooLong: ["Choose a recording up to 30 minutes and 64 MiB.", "30 मिनट और 64 MiB तक की रिकॉर्डिंग चुनें।", "30 منٹ اور 64 MiB تک کی ریکارڈنگ چنیں۔"],
  invalidAudio: ["Could not read the audio. Choose a supported file with one audio track and no video.", "फ़ाइल नहीं पढ़ पाए। एक आवाज़ वाली ऑडियो फ़ाइल चुनें, वीडियो नहीं।", "فائل نہیں کھلی۔ ایک آڈیو ٹریک والی فائل چنیں، ویڈیو نہیں۔"],
  noVoice: ["No clear speech found. Try a recording with less background noise.", "आवाज़ साफ़ नहीं मिली। कम शोर वाली रिकॉर्डिंग चुनें।", "صاف آواز نہیں ملی۔ کم شور والی ریکارڈنگ چنیں۔"],
  importFailed: ["Could not finish. Check the recipe book for a partial draft before retrying.", "काम पूरा नहीं हुआ। फिर कोशिश से पहले रेसिपियों में अधूरा काम देखें।", "کام مکمل نہیں ہوا۔ دوبارہ کوشش سے پہلے ترکیبوں میں ادھورا کام دیکھیں۔"],
  speech_processing_failed: ["Unable to transcribe this part", "यह हिस्सा लिखा नहीं जा सका", "یہ حصہ لکھا نہیں جا سکا"],
  pdf: ["Download PDF", "PDF डाउनलोड करें", "پی ڈی ایف ڈاؤن لوڈ کریں"],
  pdfWait: ["Preparing PDF…", "PDF बना रहे हैं…", "پی ڈی ایف بن رہی ہے…"],
  pdfError: ["Could not create the PDF. Reopen the saved recipe and try again.", "PDF नहीं बन सकी। सहेजी गई रेसिपी खोलकर फिर कोशिश करें।", "پی ڈی ایف نہیں بن سکی۔ محفوظ ترکیب دوبارہ کھول کر کوشش کریں۔"],
  language: ["Language", "भाषा", "زبان"],
  skipMain: ["Skip to content", "मुख्य भाग पर जाएँ", "اصل مواد پر جائیں"],
  nav: ["Main navigation", "मुख्य मेन्यू", "مرکزی مینو"],
  newRecipe: ["New recipe", "नई रेसिपी", "نئی ترکیب"],
  kitchen: ["From our kitchen", "हमारी रसोई से", "ہمارے باورچی خانے سے"],
  title: ["The family", "घर के", "گھر کے"],
  titleAccent: ["cookbook", "ज़ायके", "ذائقے"],
  intro: ["Tell Miraaz what you add, how much, and how you know it’s ready. Keep those little details in your own words.",
    "मिराज़ को बताएँ क्या डाला, कितना डाला और कैसे पता चला कि पक गया। ये छोटी-छोटी बातें अपने शब्दों में सहेजें।",
    "میراز کو بتائیں کیا ڈالا، کتنا ڈالا اور کیسے پتا چلا کہ پک گیا۔ یہ چھوٹی چھوٹی باتیں اپنے الفاظ میں محفوظ کریں۔"],
  record: ["Record a recipe", "रेसिपी रिकॉर्ड करें", "ترکیب ریکارڈ کریں"],
  sample: ["Try the sample", "नमूना देखें", "نمونہ دیکھیں"],
  lemon: ["Curry with lemon", "नींबू के साथ करी", "لیموں کے ساتھ سالن"],
  kadhai: ["Curry in a kadhai", "कड़ाही में करी", "کڑاہی میں سالن"],
  greens: ["Greens and roti", "साग और रोटी", "ساگ اور روٹی"],
  thali: ["Chickpeas and rice", "छोले और चावल", "چنے اور چاول"],
  rice: ["Rice with onions", "प्याज़ के साथ चावल", "پیاز کے ساتھ چاول"],
  recent: ["Your recipes", "आपकी रेसिपियाँ", "آپ کی ترکیبیں"],
  empty: ["Your first recipe will appear here.", "आपकी पहली रेसिपी यहाँ दिखेगी।", "آپ کی پہلی ترکیب یہاں نظر آئے گی۔"],
  emptyHint: ["Start with a sample or record your own version.", "नमूना आज़माएँ या अपनी रेसिपी रिकॉर्ड करें।", "نمونہ آزمائیں یا اپنی ترکیب ریکارڈ کریں۔"],
  loading: ["Loading recipes…", "रेसिपियाँ खुल रही हैं…", "ترکیبیں کھل رہی ہیں…"],
  listError: ["Could not load recipes. Reload and try again.", "रेसिपियाँ नहीं खुलीं। पेज फिर खोलें।", "ترکیبیں نہیں کھل سکیں۔ صفحہ دوبارہ کھولیں۔"],
  how: ["How will you cook?", "कैसे बताएँगे?", "کیسے بتائیں گے؟"],
  input: ["Choose input", "तरीका चुनें", "طریقہ چنیں"],
  speak: ["Speak or type in Hindi or Hinglish, or import a recording. Choose the spoken language separately.",
    "हिंदी या हिंग्लिश में बोलें या लिखें। रिकॉर्डिंग की भाषा अलग से चुनें।",
    "ہندی یا ہنگلش میں بولیں یا لکھیں۔ ریکارڈنگ کی زبان الگ چنیں۔"],
  live: ["Live microphone", "माइक पर बोलें", "مائیک پر بولیں"],
  wav: ["Prerecorded WAV", "पहले से रिकॉर्ड की गई WAV", "پہلے سے ریکارڈ کی گئی WAV"],
  typed: ["Typed", "लिखी हुई", "تحریری"],
  type: ["Type lines", "लिखकर बताएँ", "لکھ کر بتائیں"],
  chooseWav: ["Choose a mono WAV with only the cook’s voice and permission.", "सहमति से रिकॉर्ड की गई एक व्यक्ति की मोनो WAV चुनें।", "رضامندی سے ریکارڈ کی گئی ایک شخص کی مونو WAV چنیں۔"],
  speechHelp: ["Audio needs local Whisper. You can type or try the sample now.", "ऑडियो के लिए स्थानीय Whisper चाहिए। अभी लिखें या नमूना देखें।", "آڈیو کے لیے مقامی Whisper چاہیے۔ ابھی لکھیں یا نمونہ دیکھیں۔"],
  clips: ["Keep voice clips?", "आवाज़ भी रखें?", "آواز بھی رکھیں؟"],
  noClips: ["Keep text only and discard audio after processing", "सिर्फ़ लिखे शब्द रखें और काम पूरा होने पर आवाज़ मिटाएँ", "صرف تحریر رکھیں اور کام مکمل ہونے پر آواز مٹا دیں"],
  yesClips: ["Save voice clips with this recipe", "रेसिपी के साथ आवाज़ भी रखें", "ترکیب کے ساتھ آواز بھی رکھیں"],
  consent: ["Only record with permission. The recipe, transcript, decision history and any selected clips stay on this device, unencrypted, until you delete them.",
    "सहमति लेकर ही रिकॉर्ड करें। रेसिपी, बोले हुए शब्द, बदलाव और चुनी गई आवाज़ इसी डिवाइस पर बिना एन्क्रिप्शन के रहेंगे, जब तक आप इन्हें मिटा न दें।",
    "اجازت سے ہی ریکارڈ کریں۔ ترکیب، بولے گئے الفاظ، تبدیلیاں اور منتخب آواز اسی آلے پر بغیر انکرپشن کے رہیں گے جب تک آپ انہیں مٹا نہ دیں۔"],
  start: ["Start", "शुरू करें", "شروع کریں"],
  allow: ["Allow microphone & start", "माइक की अनुमति दें और शुरू करें", "مائیک کی اجازت دیں اور شروع کریں"],
  cancel: ["Cancel", "रद्द करें", "منسوخ کریں"],
  stop: ["Finish & review", "पूरा करके जाँचें", "مکمل کر کے دیکھیں"],
  pause: ["Pause", "रोकें", "روکیں"],
  resume: ["Resume", "जारी रखें", "جاری رکھیں"],
  paused: ["Paused", "रुका हुआ", "رکا ہوا"],
  stopped: ["Stopped", "बंद", "بند"],
  finishing: ["Finishing recipe…", "रेसिपी तैयार हो रही है…", "ترکیب تیار ہو رہی ہے…"],
  connecting: ["Connecting…", "जुड़ रहे हैं…", "رابطہ ہو رہا ہے…"],
  listening: ["Listening", "सुन रहे हैं", "سن رہے ہیں"],
  ready: ["Ready for typed lines", "लिखने के लिए तैयार", "لکھنے کے لیے تیار"],
  replaying: ["Replaying sample text", "नमूना चल रहा है", "نمونہ چل رہا ہے"],
  playing: ["Replaying WAV", "WAV चल रही है", "WAV چل رہی ہے"],
  loadWav: ["Loading WAV…", "WAV खुल रही है…", "WAV کھل رہی ہے…"],
  replayLabel: ["Sample text processed now", "नमूने के शब्दों से अभी रेसिपी बन रही है", "نمونے کے الفاظ سے ابھی ترکیب بن رہی ہے"],
  wavLabel: ["Prerecorded audio replay, processed by Miraaz during this take", "पहले की रिकॉर्डिंग से मिराज़ अभी रेसिपी बना रहा है", "پرانی ریکارڈنگ سے میراز ابھی ترکیب بنا رہا ہے"],
  typeLine: ["Type a line", "एक लाइन लिखें", "ایک سطر لکھیں"],
  send: ["Send", "भेजें", "بھیجیں"],
  asks: ["Miraaz asks", "मिराज़ का सवाल", "میراز کا سوال"],
  hintType: ["Type your answer or skip.", "जवाब लिखें या छोड़ दें।", "جواب لکھیں یا چھوڑ دیں۔"],
  hintLive: ["Answer aloud or skip.", "जवाब बोलें या छोड़ दें।", "جواب دیں یا چھوڑ دیں۔"],
  hintReplay: ["Waiting for the next phrase.", "अगली बात का इंतज़ार है।", "اگلی بات کا انتظار ہے۔"],
  attach: ["Attach to this step", "इस चरण से जोड़ें", "اس مرحلے سے جوڑیں"],
  skip: ["Skip", "छोड़ें", "چھوڑیں"],
  save: ["Save recipe", "रेसिपी सहेजें", "ترکیب محفوظ کریں"],
  savePartial: ["Save as incomplete", "अधूरी सहेजें", "نامکمل محفوظ کریں"],
  saved: ["Saved", "सहेजी गई", "محفوظ"],
  recording: ["In progress", "बन रही है", "جاری ہے"],
  review: ["Ready for review", "जाँच के लिए तैयार", "جائزے کے لیے تیار"],
  check: ["Review your recipe", "अपनी रेसिपी जाँचें", "اپنی ترکیب دیکھیں"],
  savedPartial: ["Saved incomplete", "अधूरी सहेजी गई", "نامکمل محفوظ"],
  opening: ["Opening recipe…", "रेसिपी खुल रही है…", "ترکیب کھل رہی ہے…"],
  openError: ["Cannot open this recipe. Return to the book and retry.", "रेसिपी नहीं खुली। वापस जाकर फिर कोशिश करें।", "ترکیب نہیں کھلی۔ واپس جا کر دوبارہ کوشش کریں۔"],
  retry: ["Could not apply this change. Reopen the recipe and retry.", "बदलाव नहीं हुआ। रेसिपी फिर खोलकर कोशिश करें।", "تبدیلی نہیں ہوئی۔ ترکیب دوبارہ کھول کر کوشش کریں۔"],
  delete: ["Delete", "मिटाएँ", "مٹائیں"],
  confirmDelete: ["Delete this recipe?", "यह रेसिपी मिटाएँ?", "یہ ترکیب مٹائیں؟"],
  deleteHint: ["This permanently removes the recipe, its photo, voice clips, transcript and history from Miraaz.", "रेसिपी, उसकी तस्वीर, आवाज़, लिखे शब्द और इतिहास मिराज़ से हमेशा के लिए मिट जाएँगे।", "ترکیب، اس کی تصویر، آواز، تحریر اور تاریخ میراز سے ہمیشہ کے لیے مٹ جائیں گی۔"],
  deleteRecipe: ["Delete recipe", "रेसिपी मिटाएँ", "ترکیب مٹائیں"],
  deleted: ["Recipe deleted.", "रेसिपी मिट गई।", "ترکیب مٹ گئی۔"],
  computer_local: ["Stored on the connected computer", "जुड़े कंप्यूटर पर सुरक्षित", "منسلک کمپیوٹر پر محفوظ"],
  computer_consent: ["Only record with permission. Audio goes to the connected computer. The recipe, transcript, decisions and selected clips remain there until deleted.",
    "अनुमति लेकर ही रिकॉर्ड करें। आवाज़ जुड़े कंप्यूटर पर जाएगी। रेसिपी, बोले हुए शब्द, बदलाव और चुनी गई क्लिप मिटाने तक वहीं रहेंगी।",
    "صرف اجازت سے ریکارڈ کریں۔ آواز منسلک کمپیوٹر پر جائے گی۔ ترکیب، تحریر، فیصلے اور منتخب کلپس حذف ہونے تک وہیں رہیں گے۔"],
  computer_photoHint: ["Choose a photo you can share with the connected computer. A copy stays there until removed.", "अनुमति वाली तस्वीर चुनें। उसकी कॉपी जुड़े कंप्यूटर पर मिटाने तक रहेगी।", "اجازت والی تصویر چنیں۔ اس کی نقل منسلک کمپیوٹر پر حذف ہونے تک رہے گی۔"],
  hosted_local: ["Private cloud preview", "निजी क्लाउड प्रीव्यू", "نجی کلاؤڈ پری ویو"],
  hosted_consent: ["Only use audio you have permission to process. This preview sends audio to your cloud workspace. The transcript, recipe, history and optional clips stay there unencrypted until deleted.",
    "सिर्फ़ अनुमति वाली आवाज़ भेजें। ऑडियो आपके क्लाउड वर्कस्पेस में जाएगा। लिखे शब्द, रेसिपी, बदलाव और चुनी हुई आवाज़ मिटाने तक वहाँ बिना एन्क्रिप्शन के रहेंगे।",
    "صرف اجازت والی آواز بھیجیں۔ آڈیو آپ کے کلاؤڈ ورک اسپیس میں جائے گی۔ تحریر، ترکیب، تبدیلیاں اور منتخب آواز حذف کرنے تک وہاں بغیر انکرپشن کے رہیں گی۔"],
  hosted_photoHint: ["Choose a photo you can share with your private cloud workspace. It stays there without location data until removed.", "अनुमति वाली तस्वीर चुनें। उसकी कॉपी जगह की जानकारी के बिना क्लाउड में मिटाने तक रहेगी।", "اجازت والی تصویر چنیں۔ یہ مقام کی معلومات کے بغیر حذف کرنے تک کلاؤڈ میں رہے گی۔"],
  local: ["Stored on this device", "इसी डिवाइस पर सुरक्षित", "اسی آلے پر محفوظ"],
  checking: ["Checking local services…", "स्थानीय सेवाएँ जाँच रहे हैं…", "مقامی خدمات کی جانچ ہو رہی ہے…"],
  text: ["Text only", "सिर्फ़ शब्द", "صرف تحریر"],
  offline: ["Server unavailable. Reload to reconnect.", "सर्वर उपलब्ध नहीं है। पेज फिर खोलें।", "سرور دستیاب نہیں۔ صفحہ دوبارہ کھولیں۔"],
  backlog: ["Phrases processing / frames queued", "बातें समझी जा रही हैं / फ़्रेम कतार में", "باتیں سمجھی جا رہی ہیں / فریم قطار میں"],
  unavailable: ["Unavailable", "उपलब्ध नहीं", "دستیاب نہیں"],
  lost: ["Connection lost. Check incomplete recipes in your book.", "संपर्क टूट गया। अपनी अधूरी रेसिपियाँ देखें।", "رابطہ ٹوٹ گیا۔ اپنی نامکمل ترکیبیں دیکھیں۔"],
  micError: ["Check microphone permission or choose text mode.", "माइक की अनुमति जाँचें या लिखने का विकल्प चुनें।", "مائیک کی اجازت دیکھیں یا لکھنے کا طریقہ چنیں۔"],
  micRetry: ["Microphone unavailable. Resume to retry or finish.", "माइक उपलब्ध नहीं है। फिर कोशिश करें या पूरा करें।", "مائیک دستیاب نہیں۔ دوبارہ کوشش کریں یا مکمل کریں۔"],
  wavError: ["Please choose a playable mono WAV.", "चलने लायक मोनो WAV चुनें।", "قابل استعمال مونو WAV چنیں۔"],
  fragment: ["Waiting for the rest of that phrase…", "बाकी बात का इंतज़ार है…", "باقی بات کا انتظار ہے…"],
  updated: ["Recipe updated", "रेसिपी बदल गई", "ترکیب بدل گئی"],
  answered: ["Answer recorded", "जवाब दर्ज हुआ", "جواب درج ہوا"],
  recipe: ["Your recipe", "आपकी रेसिपी", "آپ کی ترکیب"],
  noSteps: ["No steps yet. Try “Do chamach ghee daala.”", "अभी कोई चरण नहीं है। जैसे “दो चम्मच घी डाला।”", "ابھی کوئی مرحلہ نہیں۔ مثال کے طور پر “Do chamach ghee daala.”"],
  corrected: ["Corrected", "सुधारा गया", "تصحیح شدہ"],
  history: ["Correction history & sources", "सुधार और मूल शब्द", "تصحیح اور اصل الفاظ"],
  sources: ["Sources", "मूल शब्द", "اصل الفاظ"],
  qty: ["Amount", "मात्रा", "مقدار"],
  qty_max: ["Range end", "अधिकतम मात्रा", "زیادہ سے زیادہ مقدار"],
  amount_text: ["Spoken amount", "बोली गई मात्रा", "بتائی گئی مقدار"],
  unit: ["Measure", "माप", "پیمائش"],
  ingredient: ["Ingredient", "सामग्री", "جزو"],
  revision: ["Revision", "बदलाव", "تبدیلی"],
  source: ["Source", "स्रोत", "ماخذ"],
  rules: ["Rules", "नियम", "اصول"],
  agent: ["Agent", "एजेंट", "ایجنٹ"],
  open: ["Open details", "बाकी बातें", "باقی باتیں"],
  needs: ["Needs review", "जाँचें", "جائزہ لیں"],
  heldPhrases: ["Phrases to check", "इन बातों को जाँचें", "ان باتوں کا جائزہ لیں"],
  heldHelp: ["These phrases didn’t change the recipe.", "इन बातों से रेसिपी में कोई बदलाव नहीं हुआ।", "ان باتوں سے ترکیب میں کوئی تبدیلی نہیں ہوئی۔"],
  fixPhrase: ["Edit in a copy", "कॉपी में बदलें", "نقل میں بدلیں"],
  heldAmount: ["The amount or unit was unclear.", "मात्रा या इकाई साफ़ नहीं थी।", "مقدار یا پیمانے کی وضاحت نہیں ہوئی۔"],
  heldIngredient: ["The ingredient was unclear.", "कौन सी सामग्री है, यह साफ़ नहीं था।", "یہ واضح نہیں تھا کہ کون سا جزو ہے۔"],
  heldPhase: ["Was this already done or still to come?", "यह हो चुका था या अभी करना था?", "یہ ہو چکا تھا یا ابھی کرنا تھا؟"],
  heldTarget: ["Which step do these words refer to?", "यह बात किस चरण के बारे में है?", "یہ بات کس مرحلے کے بارے میں ہے؟"],
  heldCue: ["How can you tell when it’s ready?", "कैसे पता चलेगा कि यह तैयार है?", "کیسے پتا چلے گا کہ یہ تیار ہے؟"],
  heldFragment: ["The phrase seems unfinished.", "बात अधूरी लगती है।", "بات ادھوری لگتی ہے۔"],
  heldOperation: ["Should this add a step, change one or leave the recipe as it is?", "नया चरण जोड़ें, किसी चरण को बदलें या रेसिपी वैसी ही रखें?", "نیا مرحلہ شامل کریں، کوئی مرحلہ بدلیں یا ترکیب ویسی ہی رہنے دیں؟"],
  heldOutput: ["Miraaz couldn’t verify the suggested change.", "मिराज़ सुझाए गए बदलाव की पुष्टि नहीं कर सका।", "میراز تجویز کردہ تبدیلی کی تصدیق نہیں کر سکا۔"],
  heldUnknown: ["Miraaz couldn’t identify a clear instruction.", "मिराज़ को साफ़ निर्देश नहीं मिला।", "میراز کو واضح ہدایت نہیں ملی۔"],
  confirm: ["Needs confirmation", "पुष्टि करें", "تصدیق کریں"],
  expired: ["Unanswered", "अनुत्तरित", "جواب نہیں دیا"],
  skipped: ["Skipped", "छोड़ दिया", "چھوڑ دیا"],
  asked: ["Asked", "पूछा गया", "پوچھا گیا"],
  play: ["Play voice", "आवाज़ सुनें", "آواز سنیں"],
  playingClip: ["Stop playback", "आवाज़ रोकें", "آواز روکیں"],
  noClip: ["Clip unavailable", "आवाज़ उपलब्ध नहीं", "آواز دستیاب نہیں"],
  trace: ["How Miraaz decided", "मिराज़ ने कैसे तय किया", "میراز نے کیسے فیصلہ کیا"],
  clip_unavailable: ["Voice clip unavailable", "आवाज़ उपलब्ध नहीं है", "آواز دستیاب نہیں"],
  speech_unrecognized: ["Could not hear that phrase clearly", "यह बात साफ़ नहीं सुनाई दी", "بات صاف سنائی نہیں دی"],
  interrupted: ["Session interrupted", "रिकॉर्डिंग बीच में रुक गई", "ریکارڈنگ درمیان میں رک گئی"],
  recording_in_progress: ["Already recording in another window", "दूसरी विंडो में रिकॉर्डिंग जारी है", "دوسری ونڈو میں ریکارڈنگ جاری ہے"],
  speech_unavailable: ["Speech recognition is unavailable", "आवाज़ पहचानने की सुविधा उपलब्ध नहीं", "آواز کی شناخت دستیاب نہیں"],
  device_lost: ["Audio device disconnected", "ऑडियो डिवाइस का संपर्क टूटा", "آڈیو آلے سے رابطہ ٹوٹ گیا"],
  gap: ["Missing audio. Please start a new take.", "कुछ आवाज़ छूट गई। फिर से रिकॉर्ड करें।", "کچھ آواز رہ گئی۔ دوبارہ ریکارڈ کریں۔"],
  partial: ["Part of the recording may be missing.", "रिकॉर्डिंग का कुछ हिस्सा छूट सकता है।", "ریکارڈنگ کا کچھ حصہ رہ گیا ہو سکتا ہے۔"],
  photo: ["Add photo", "तस्वीर जोड़ें", "تصویر لگائیں"],
  changePhoto: ["Change photo", "तस्वीर बदलें", "تصویر بدلیں"],
  removePhoto: ["Remove photo", "तस्वीर हटाएँ", "تصویر ہٹائیں"],
  gallery: ["View all 7 photos", "सभी 7 तस्वीरें देखें", "ساتوں تصاویر دیکھیں"],
  resetPhoto: ["Use original cover", "पहली तस्वीर लगाएँ", "اصل تصویر لگائیں"],
  onward: ["onward", "से आगे", "سے آگے"],
  photoTitle: ["Recipe cover", "रेसिपी की तस्वीर", "ترکیب کی تصویر"],
  photoHint: ["Choose a photo you have permission to use. Miraaz keeps a local copy without location data until you remove it.", "अनुमति वाली तस्वीर चुनें। हटाने तक उसकी एक कॉपी बिना स्थान की जानकारी के यहीं रहेगी।", "اجازت والی تصویر چنیں۔ ہٹانے تک اس کی ایک نقل مقام کی معلومات کے بغیر یہیں رہے گی۔"],
  upload: ["Choose from device", "डिवाइस से चुनें", "آلے سے چنیں"],
  photoError: ["Choose a still JPEG, PNG or WebP up to 8 MB and 24 megapixels.", "JPEG, PNG या WebP चुनें। अधिकतम 8 MB और 24 मेगापिक्सल।", "JPEG، PNG یا WebP چنیں۔ زیادہ سے زیادہ 8 MB اور 24 میگا پکسل۔"],
  changeDone: ["Cover updated", "तस्वीर बदल गई", "تصویر بدل گئی"],
  cook: ["Cook step by step", "एक-एक चरण देखें", "ایک ایک مرحلہ دیکھیں"],
  next: ["Next", "आगे", "اگلا"],
  previous: ["Previous", "पीछे", "پچھلا"],
  close: ["Close", "बंद करें", "بند کریں"],
  finish: ["Back to recipe", "रेसिपी पर लौटें", "ترکیب پر واپس جائیں"],
  error: ["Something went wrong. Please try again.", "कुछ गड़बड़ हुई। फिर कोशिश करें।", "کوئی خرابی ہوئی۔ دوبارہ کوشش کریں۔"],
};

// Shared with the offline PDF renderer.
const terms = await (await fetch("./recipe-terms.json")).json();
const locales = ["en","hi","ur"];
export let lang = "en";
export function t(key) {
  if (!key) return "";
  return (Object.hasOwn(copy, key) ? copy[key] : Object.hasOwn(terms, key) ? terms[key] : null)?.[locales.indexOf(lang)] ?? key;
}
export function setLanguage(value) {
  lang = locales.includes(value) ? value : "en";
  document.documentElement.lang = lang;
  document.documentElement.dir = lang === "ur" ? "rtl" : "ltr";
  document.getElementById("language").value = lang;
  for (const node of document.querySelectorAll("[data-i18n]")) node.textContent = t(node.dataset.i18n);
  for (const node of document.querySelectorAll("[data-label]")) node.setAttribute("aria-label", t(node.dataset.label));
  try { localStorage.setItem("miraaz-language", lang); } catch { /* Storage may be disabled. */ }
}
export function initLanguage() {
  let selected;
  try { selected = localStorage.getItem("miraaz-language"); } catch { /* Use browser locale. */ }
  setLanguage(selected || navigator.language.split("-")[0]);
}
// Only show a default photograph for a dish identified by its owner.
export function kitchenCover(name) {
  const title = name?.trim().toLowerCase();
  if (["palak chicken", "पालक चिकन", "پالک چکن"].includes(title)) return "palak";
  if (["mutton nihari", "मटन निहारी", "مٹن نہاری"].includes(title)) return "nihari";
  return null;
}
export function dish(name, mode) {
  if (mode === "written" && name) return name;
  if (!name) return t("untitled");
  if (name.toLowerCase() === "gajar ka halwa") return t("dish");
  if (kitchenCover(name)) return t(kitchenCover(name));
  return name;
}
export function question(q, state) {
  if (q.kind === "cue" && q.pending_proposal_json) {
    const quote = JSON.parse(q.pending_proposal_json).cue_text;
    return ["Attach this cue?", "यह संकेत जोड़ें?", "یہ نشانی شامل کریں؟"][locales.indexOf(lang)] + " “" + quote + "”";
  }
  if (q.kind === "cue") {
    const i = state.steps.findIndex(s => s.id === q.target_step_id);
    const prior = t(state.steps[i-1]?.ingredient);
    const next = state.steps[i];
    if (prior && next?.action === "daalna" && next.ingredient) {
      const food = t(next.ingredient);
      return [`How did you know the ${prior} would be ready for the ${food}?`,
        `${food} डालने से पहले कैसे पता चला कि ${prior} तैयार थी?`,
        `${food} ڈالنے سے پہلے کیسے پتا چلا کہ ${prior} تیار تھی؟`][locales.indexOf(lang)];
    }
  }
  if (q.kind === "clarify" && q.pending_proposal_json) {
    const p = JSON.parse(q.pending_proposal_json);
    const ix = locales.indexOf(lang);
    if (p.note === "repeat") return ["Did you add this again or repeat the same step?", "फिर से डाला या वही बात दोहराई?", "دوبارہ ڈالا یا وہی بات دہرائی؟"][ix];
    if (q.options.includes("dhai")) return ["Did you mean dhai (2½) or dahi (yogurt)?", "ढाई या दही?", "ڈھائی یا دہی؟"][ix];
    if (q.options.length) return ["Which step should change?", "कौन सा चरण बदलें?", "کون سا مرحلہ بدلیں؟"][ix];
    return ["Could you say that again?", "फिर से बताएँगे?", "دوبارہ بتائیں گے؟"][ix];
  }
  return q.text;
}


export function reasonKey(reason) {
  if (["missing_audio", "buffer_full", "audio_gap_restart_session", "audio_overload_restart_session"].includes(reason)) return "gap";
  if (reason === "connection_lost") return "lost";
  return Object.hasOwn(copy, reason) ? reason : "partial";
}
