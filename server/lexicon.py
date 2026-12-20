"""Hindi / Hinglish lexicon.

Maps Roman spelling variants and Devanagari words to one canonical Roman token, so the
rules engine reads either script the same way. Unknown words pass through unchanged.
"""

from __future__ import annotations

import re
import unicodedata

_SPACE_RE = re.compile(r"\s+")
_MEASURE_RE = re.compile(r"(?<!\S)(\d{1,8}(?:\.\d{1,6})?)([^\d\s]\S*)")
_JOINERS = str.maketrans("", "", "\u200c\u200d\ufeff")

# Quantities (canonical keys) and multiplier modifiers.
QTY_WORDS: dict[str, float] = {
    "ek": 1.0,
    "do": 2.0,
    "teen": 3.0,
    "chaar": 4.0,
    "paanch": 5.0,
    "aadha": 0.5,
    "dedh": 1.5,
    "dhai": 2.5,
}
QTY_MODIFIERS: dict[str, float] = {"sava": 0.25, "paune": -0.25}

# Variant -> canonical unit.
UNITS: dict[str, str] = {
    "teaspoon": "tsp", "teaspoons": "tsp", "tsp": "tsp",
    "tablespoon": "tbsp", "tablespoons": "tbsp", "tbsp": "tbsp",
    "spoons": "chamach", "cups": "cup", "kilograms": "kilo", "litres": "litre",
    "चम्मचों": "chamach", "चमचा": "chamach", "चमचे": "chamach",
    "chamach": "chamach",
    "chammach": "chamach",
    "chamcha": "chamach",
    "chammch": "chamach",
    "chamch": "chamach",
    "spoon": "chamach",
    "चम्मच": "chamach",
    "चमच": "chamach",
    "katori": "katori",
    "katoree": "katori",
    "कटोरी": "katori",
    "kilo": "kilo",
    "kg": "kilo",
    "kilogram": "kilo",
    "किलो": "kilo",
    "gram": "gram",
    "grams": "gram",
    "gm": "gram",
    "ग्राम": "gram",
    "litre": "litre",
    "liter": "litre",
    "ltr": "litre",
    "लीटर": "litre",
    "glass": "glass",
    "gilas": "glass",
    "गिलास": "glass",
    "cup": "cup",
    "कप": "cup",
    "mutthi": "mutthi",
    "muthi": "mutthi",
    "मुट्ठी": "mutthi",
    "chutki": "chutki",
    "chutkee": "chutki",
    "चुटकी": "chutki",
}

# Variant -> canonical ingredient.
INGREDIENTS: dict[str, str] = {
    "butter": "makkhan", "makhan": "makkhan", "मक्खन": "makkhan",
    "cream": "cream", "क्रीम": "cream", "मलाई": "malai", "malai": "malai",
    "spinach": "palak", "palak": "palak", "पालक": "palak",
    "चिकन": "chicken", "chicken": "chicken", "मुर्ग": "chicken",
    "मटन": "mutton", "mutton": "mutton",
    "rice": "chawal", "चावल": "chawal", "chawal": "chawal",
    "आलू": "aloo", "aloo": "aloo", "potato": "aloo", "potatoes": "aloo",
    "धनिया": "dhaniya", "coriander": "dhaniya", "dhaniya": "dhaniya",
    "jeera": "jeera", "जीरा": "jeera", "cumin": "jeera",
    "tel": "tel", "तेल": "tel", "oil": "tel",
    "ghee": "ghee",
    "ghi": "ghee",
    "घी": "ghee",
    "gajar": "gajar",
    "gaajar": "gajar",
    "gajr": "gajar",
    "carrot": "gajar",
    "carrots": "gajar",
    "गाजर": "gajar",
    "doodh": "doodh",
    "dudh": "doodh",
    "dhoodh": "doodh",
    "milk": "doodh",
    "दूध": "doodh",
    "दुध": "doodh",
    "cheeni": "cheeni",
    "chini": "cheeni",
    "sugar": "cheeni",
    "चीनी": "cheeni",
    "khoya": "khoya",
    "khoa": "khoya",
    "khoye": "khoya",
    "खोया": "khoya",
    "खोवा": "khoya",
    "elaichi": "elaichi",
    "elaychi": "elaichi",
    "illaichi": "elaichi",
    "cardamom": "elaichi",
    "इलायची": "elaichi",
    "kaju": "kaju",
    "kaaju": "kaju",
    "cashew": "kaju",
    "cashews": "kaju",
    "काजू": "kaju",
    "badam": "badam",
    "badaam": "badam",
    "almond": "badam",
    "almonds": "badam",
    "बादाम": "badam",
    "kishmish": "kishmish",
    "kishmis": "kishmish",
    "raisin": "kishmish",
    "raisins": "kishmish",
    "किशमिश": "kishmish",
    "pyaaz": "pyaaz",
    "pyaz": "pyaaz",
    "pyaj": "pyaaz",
    "onion": "pyaaz",
    "onions": "pyaaz",
    "प्याज": "pyaaz",
    "प्याज़": "pyaaz",
    "tamatar": "tamatar",
    "tamaatar": "tamatar",
    "tomato": "tamatar",
    "tomatoes": "tamatar",
    "टमाटर": "tamatar",
    "paani": "paani",
    "pani": "paani",
    "paanee": "paani",
    "water": "paani",
    "पानी": "paani",
    "dahi": "dahi",
    "curd": "dahi",
    "yogurt": "dahi",
    "yoghurt": "dahi",
    "दही": "dahi",
    "namak": "namak",
    "salt": "namak",
    "नमक": "namak",
    "haldi": "haldi",
    "haldee": "haldi",
    "turmeric": "haldi",
    "हल्दी": "haldi",
    "mirch": "mirch",
    "mirchi": "mirch",
    "mirchee": "mirch",
    "chilli": "mirch",
    "chili": "mirch",
    "मिर्च": "mirch",
    "मिर्ची": "mirch",
    "adrak": "adrak",
    "adarak": "adrak",
    "ginger": "adrak",
    "अदरक": "adrak",
    "lehsun": "lehsun",
    "lahsun": "lehsun",
    "garlic": "lehsun",
    "लहसुन": "lehsun",
    "लहसन": "lehsun",
}

# Variant -> canonical verb. Future forms (daalenge, daalungi) are not listed here;
# is_future_verb() detects them instead.
ADD_VERBS: dict[str, str] = {
    "add": "daalna", "added": "daalna", "pour": "daalna", "poured": "daalna",
    "ऐड": "daalna", "डालिये": "daalna", "डालेंगी": "daalna",
    "daal": "daalna",
    "daala": "daalna",
    "daali": "daalna",
    "daale": "daalna",
    "daalo": "daalna",
    "daalna": "daalna",
    "daalnaa": "daalna",
    "daalen": "daalna",
    "daalein": "daalna",
    "daaliye": "daalna",
    "dala": "daalna",
    "dali": "daalna",
    "dale": "daalna",
    "dalo": "daalna",
    "daldo": "daalna",
    "daaldo": "daalna",
    "dalaa": "daalna",
    "daalaa": "daalna",
    "dalee": "daalna",
    "डालेंगे": "daalna", "डालूंगा": "daalna", "डालूँगी": "daalna",
    "डाल": "daalna",
    "डाला": "daalna",
    "डाली": "daalna",
    "डाले": "daalna",
    "डालो": "daalna",
    "डालना": "daalna",
    "डालें": "daalna",
    "डालिए": "daalna",
    "डाल्यो": "daalna",
}
COOK_VERBS: dict[str, str] = {
    "stir": "chalana", "stirred": "chalana", "boil": "ubalna", "boiled": "ubalna",
    "cook": "pakana", "cooked": "pakana", "sauté": "bhunna", "saute": "bhunna",
    "भूनिए": "bhunna", "भूनिये": "bhunna", "पकाएं": "pakana", "पकाएँ": "pakana",
    "bhuno": "bhunna",
    "bhuna": "bhunna",
    "bhun": "bhunna",
    "bhoono": "bhunna",
    "bhoon": "bhunna",
    "bhoona": "bhunna",
    "bhunna": "bhunna",
    "bhunein": "bhunna",
    "भूनो": "bhunna",
    "भूना": "bhunna",
    "भून": "bhunna",
    "भूनें": "bhunna",
    "भूनना": "bhunna",
    "भुनो": "bhunna",
    "भुना": "bhunna",
    "भुन": "bhunna",
    "pakao": "pakana",
    "pakaao": "pakana",
    "pakana": "pakana",
    "pakaana": "pakana",
    "पकाओ": "pakana",
    "पकाना": "pakana",
    "ubalo": "ubalna",
    "ubaalo": "ubalna",
    "ubalne": "ubalna",
    "ubalna": "ubalna",
    "उबालो": "ubalna",
    "उबालें": "ubalna", "उबालिए": "ubalna", "उबालिये": "ubalna",
    "उबालना": "ubalna",
    "galao": "galana",
    "galaao": "galana",
    "galana": "galana",
    "galaana": "galana",
    "गलाओ": "galana",
    "गलाना": "galana",
    "sukhao": "sukhana",
    "sukhaao": "sukhana",
    "sukhana": "sukhana",
    "सुखाओ": "sukhana",
    "सुखाना": "sukhana",
    "chalao": "chalana",
    "chalaao": "chalana",
    "chalana": "chalana",
    "चलाओ": "chalana",
    "चलाना": "chalana",
}
PREP_VERBS: dict[str, str] = {
    "लेना": "lena", "ले": "lena", "लिया": "lena", "लीजिए": "lena",
    "take": "lena", "took": "lena", "lena": "lena",
    "पीसेंगे": "peesna", "काटे": "kaatna", "काटें": "kaatna",
    "chop": "kaatna", "chopped": "kaatna", "cut": "kaatna",
    "grate": "grate",
    "grated": "grate",
    "kaddukas": "grate",
    "कद्दूकस": "grate",
    "kaato": "kaatna",
    "kaat": "kaatna",
    "kaatna": "kaatna",
    "kaatiye": "kaatna",
    "काटो": "kaatna",
    "काटिए": "kaatna", "काटिये": "kaatna",
    "काट": "kaatna",
    "काटना": "kaatna",
    "peeso": "peesna",
    "pees": "peesna",
    "peesna": "peesna",
    "peesi": "peesna",
    "पीसो": "peesna",
    "पीसें": "peesna", "पीसिए": "peesna", "पीसिये": "peesna",
    "पीस": "peesna",
    "पीसना": "peesna",
    "bhigo": "bhigona",
    "bhigoo": "bhigona",
    "bhigona": "bhigona",
    "bhigao": "bhigona",
    "भिगो": "bhigona",
    "भिगोना": "bhigona",
    "भिगाओ": "bhigona",
}

# Quantity words and modifiers, in Roman and Devanagari.
_NUMBER_VARIANTS: dict[str, str] = {
    "one": "ek", "two": "do", "three": "teen", "four": "chaar", "five": "paanch",
    "half": "aadha", "आधी": "aadha", "aadhi": "aadha",
    "ek": "ek",
    "एक": "ek",
    "do": "do",
    "दो": "do",
    "teen": "teen",
    "तीन": "teen",
    "chaar": "chaar",
    "char": "chaar",
    "चार": "chaar",
    "paanch": "paanch",
    "panch": "paanch",
    "पांच": "paanch",
    "पाँच": "paanch",
    "aadha": "aadha",
    "aadhaa": "aadha",
    "adha": "aadha",
    "आधा": "aadha",
    "dedh": "dedh",
    "डेढ़": "dedh",
    "डेढ": "dedh",
    "dhai": "dhai",
    "dhaai": "dhai",
    "dhaayi": "dhai",
    "ढाई": "dhai",
    "sava": "sava",
    "सवा": "sava",
    "paune": "paune",
    "पौने": "paune",
}

# Negation, hypothetical, transition, cue connectors, and pronoun / skip words.
_MISC_VARIANTS: dict[str, str] = {
    "nahi": "nahi",
    "nahin": "nahi",
    "nahee": "nahi",
    "nai": "nahi",
    "नहीं": "nahi",
    "नही": "nahi",
    "नहि": "nahi",
    "mat": "mat",
    "मत": "mat",
    "agar": "agar",
    "अगर": "agar",
    "yadi": "yadi",
    "यदि": "yadi",
    "now": "ab", "then": "phir",
    "ab": "ab",
    "अब": "ab",
    "bas": "bas",
    "बस": "bas",
    "phir": "phir",
    "fir": "phir",
    "फिर": "phir",
    "jab": "jab",
    "जब": "jab",
    "tab": "tab",
    "तब": "tab",
    "tak": "tak",
    "तक": "tak",
    "tha": "tha",
    "thaa": "tha",
    "था": "tha",
    "thi": "thi",
    "thee": "thi",
    "थी": "thi",
    "jo": "jo",
    "जो": "jo",
    "woh": "woh",
    "vo": "woh",
    "wo": "woh",
    "vah": "woh",
    "वो": "woh",
    "वह": "woh",
    "pehle": "pehle",
    "pahle": "pehle",
    "पहले": "pehle",
    "pata": "pata",
    "पता": "pata",
    "yaad": "yaad",
    "याद": "yaad",
    "chhodo": "chhodo",
    "chodo": "chhodo",
    "छोड़ो": "chhodo",
    "छोडो": "chhodo",
    "skip": "skip",
    # Devanagari function words, so both scripts give the same tokens (T23 variants).
    "aaj": "aaj",
    "आज": "aaj",
    "का": "ka",
    "की": "ki",
    "के": "ke",
    "से": "se",
    "में": "mein",
    "है": "hai",
    "हैं": "hain",
    "रहे": "rahe",
    "रही": "rahi",
    "रहा": "raha",
    "बना": "bana",
    "निहारी": "nihari", "हलवा": "halwa",
    "halva": "halwa",
    "वापस": "wapas",
    "waapas": "wapas",
    "न": "na",
    "ना": "na",
    "आए": "aaye",
    "आये": "aaye",
    "बनाओ": "banao",
    "रास्ता": "raasta",
    "बीच": "beech",
    "क्या": "kya",
    "kyaa": "kya",
}


def _merge(*tables: dict[str, str]) -> dict[str, str]:
    """Merge variant tables, NFC-normalizing keys and adding identity entries for canonicals.

    Raises ValueError if two tables map the same spelling to different canonical tokens.
    """
    merged: dict[str, str] = {}
    for table in tables:
        for variant, canonical in table.items():
            for key, value in ((variant, canonical), (canonical, canonical)):
                norm = unicodedata.normalize("NFC", key)
                if merged.get(norm, value) != value:
                    raise ValueError(f"lexicon conflict for {norm!r}")
                merged[norm] = value
    return merged


CANON: dict[str, str] = _merge(
    _NUMBER_VARIANTS,
    _MISC_VARIANTS,
    UNITS,
    INGREDIENTS,
    ADD_VERBS,
    COOK_VERBS,
    PREP_VERBS,
)

NEGATION: set[str] = {"nahi", "mat", "na"}
HYPOTHETICAL: set[str] = {"agar", "yadi"}
TRANSITION: set[str] = {"ab", "bas", "phir"}
CUE_CONNECTORS: set[str] = {"jab", "tab", "tak"}
SKIP_PHRASES: list[str] = ["pata nahi", "nahi pata", "yaad nahi", "chhodo", "skip"]

_FUTURE_ENDINGS: tuple[str, ...] = ("enge", "engi", "enga", "unga", "ungi", "oge", "egi", "ega")


def normalize(text: str) -> str:
    """Normalize for matching only. Keep the literal transcript for evidence."""
    nfc = unicodedata.normalize("NFC", text.translate(_JOINERS)).lower()
    # A decimal point inside an amount must not turn 2.5 into a range of 2–5.
    kept = "".join(
        ch if ch == "." and i and nfc[i-1].isdigit() and nfc[i+1:i+2].isdigit()
        else " " if unicodedata.category(ch).startswith("P") else ch
        for i, ch in enumerate(nfc)
    )
    # Split only known measures, keeping the raw and canonical token indices aligned.
    spaced = _MEASURE_RE.sub(
        lambda m: f"{m[1]} {m[2]}" if m[2] in UNITS else m[0], kept
    )
    return _SPACE_RE.sub(" ", spaced).strip()


def tokens(text: str) -> list[str]:
    """Normalize, split on spaces, and map each word to its canonical token."""
    words = [CANON.get(word, word) for word in normalize(text).split()]
    # An isolated model action or a verb after an ingredient can mean "took".
    # In purpose clauses ("के लिये", "उसके लिए") it is not a prep action.
    for i, word in enumerate(words):
        if word in {"लिए", "लिये", "liye", "liya"} and (
            i == 0 or words[i-1] in INGREDIENTS.values()
        ):
            words[i] = "lena"
    return words


def is_future_verb(token: str) -> bool:
    """True for future-tense verb forms such as daalenge or daalungi."""
    return normalize(token).endswith(_FUTURE_ENDINGS)
