"""Conservative lexical routing. Unknown or conflicting evidence defers to inference."""
import re
import unicodedata

from quantity_guard import NUMS

_NUM = {w: i for i, row in enumerate(NUMS, 1) for w in row}
_NUM.update(dict.fromkeys("half aadha aadhi adha adhi आधा आधी".split(), .5))
_NUM.update(dict.fromkeys("dedh derh डेढ".split(), 1.5))
_NUM.update(dict.fromkeys("dhai ढाई".split(), 2.5))
_NUM.update({"che": 6, "chhah": 6, "छ": 6, "सवा": 1.25, "sawa": 1.25,
             "पाव": .25, "paav": .25, "पौना": .75, "pauna": .75})
_GROUPS = {
    "onion": "onions pyaaz pyaz pyaj pyaaj प्याज प्याजों",
    "garnish": "garnishing topping birista biriste barista berista बिरिस्ता बिरिस्ते बरिस्ता बरिस्ते गार्निश गार्निशिंग सजावट",
    "gravy": "ग्रेवी ग्रेवीवाले ग्रैवी",
    "pan": "kadai kadhai kadahi पैन कडाही कढाई कडाई कढाही",
    "aside": "alag अलग अलगसे reserve reserved बचाया बचाकर",
    "rest": "baaki baki बचे बची बाकी remaining remainder",
    "mixer": "mixie mixi grinder blender jar मिक्सर मिक्सी ग्राइंडर ब्लेंडर जार",
    "ginger": "adrak अदरक", "garlic": "lahsun lehsun lahsan lehsan लहसुन",
    "otherfood": "tomato tomatoes tamatar टमाटर काजू kaju cashews मसाले masala मसाला spices मिर्च mirch",
    "thin": "patla patle patli patley पतला पतले पतली महीन",
    "slices": "slice sliced slicing स्लाइस स्लाइसेस स्लाइसेज कतले कतलियाँ",
    "cubes": "cube cubed dice diced क्यूब क्यूब्स चौकोर चौकोरों डाइस square squares",
    "paste": "पेस्ट puree प्यूरी ground pisa pise pisi पीसा पिसा पिसे पिसी पीसी पीसे",
    "chop": "chopped chopping चॉप बारीक bareek barik finely",
    "pieces": "piece chunks chunk cut kata kate kati kaat kaate tukde tukdo tukdon tukda टुकडे टुकडों टुकडा काट काटे कटा कटे कटी",
    "laterblend": "peesenge peesengey peesungi peesunga pisenge पीसेंगे पीसूँगी पीसूंगी पीसूंगा पीसना peesna",
    "grind": "blend पीस pees pis ब्लेंड ग्राइंड grind",
    "blended": "पीसकर peeskar blended",
    "milk": "doodh dudh दूध", "sugar": "cheeni chini चीनी शक्कर shakkar",
    "carrot": "carrots gajar gaajar गाजर गाजरें गाजरों",
    "ghee": "घी ghi", "spoon": "spoons chamach chammach chamcha chammac चम्मच चम्मचे tbsp tbsps teaspoon teaspoons tablespoon tablespoons tsp",
    "kg": "kilo kilos kgs kilogram kilograms किलो किलोग्राम", "gram": "grams g gm gms ग्राम",
    "dry": "drying dried सूख सूखे सूखने सूखा सूखना सूखकर sukh sookh sukhe sookhe sukhne evaporates evaporate evaporated ud उड़ उड",
    "water": "pani paani पानी moisture नमी",
    "soft": "soften softened softens naram narm नरम नर्म मुलायम mulayam गल gal गलने गलें",
    "plan": "daalenge dalenge daalungi dalungi daalunga dalunga डालेंगे डालूंगी डालूँगी डालूंगा डालूँगा डालना dalna daalna डालेंगे करेंगे karenge karungi करूँगी will gonna",
    "added": "added poured daala dala daali dali daale dale डाला डाले डाली डालीं डल",
    "done": "di diya diye diyee li liya liye ki kiya karli किया करली ली लिया लिए दी दिया दिए दिये चुका चुकी चुके गया गयी गई गए गये gaya gayi gaye done finished",
    "neg": "nahi nahin nhi नहीं नही ना not no never",
    "total": "kul कुल altogether",
}
_WORD = {word: key for key, group in _GROUPS.items() for word in group.split()}


def _tokens(quote):
    s = unicodedata.normalize("NFC", quote.casefold()).replace("़", "")
    s = "".join(str(unicodedata.digit(c)) if c.isdecimal() else c for c in s)
    s = re.sub(r"(?<!\d)1/2(?!\d)", "0.5", s)
    raw = re.findall(r"\d+(?:\.\d+)?|[a-z]+|[ऀ-ॣ]+|[-–—/]|[।,.!?？;]", s)
    return [_WORD.get(t, t) for t in raw]


def _number(t):
    return float(t) if t[0].isdigit() else _NUM.get(t)


def route(task, history, quote):
    """Return one supported tag, 'skip' for clear non-evidence, or None to defer."""
    t = _tokens(quote)
    if not t:
        return "skip"
    w = set(t)
    if w.intersection("? ？ kya क्या कितने कितनी kitne kitni कब kab mat मत don शायद shayad maybe शायद approximately about around लगभग lagbhag roughly करीब kareeb".split()):
        return "skip"
    phrase = " ".join(t)
    if any(p in phrase for p in ("not sure", "neg sure", "yaad neg", "याद neg", "पता neg",
                                  "pata neg", "pakka neg", "पक्का neg", "neg pata", "neg पता")):
        return "skip"
    nums = [(i, _number(x)) for i, x in enumerate(t) if _number(x) is not None]
    for (a, x), (b, y) in zip(nums, nums[1:]):
        if x != y and (b == a + 1 or (b == a + 2 and t[a+1] in "या ya or to से se - – — /".split())):
            return "skip"
    # A correction can negate the previous value on either side of the new one.
    nums = [(i, x) for i, x in nums if t[i+1:i+2] != ["neg"]]
    # Explicit non-completion is not a fresh state. Keep positive corrections.
    denied = "neg" in w and t[0] != "neg" and (
        len(nums) == 0 and not any(x in w for x in ("laterblend", "plan"))
        and sum(x in {"slices", "paste", "cubes", "pieces", "chop", "onion", "otherfood",
                      "ginger", "garlic"} for x in t) <= 1
    )
    if denied:
        return "skip"
    if task == "halwa":
        return _halwa(t, w, nums)
    if task != "onion":
        return None
    if "mixer" in w:
        foods = w & {"onion", "ginger", "garlic", "otherfood"}
        foods -= {x for x, y in zip(t, t[1:]) if y == "neg"}
        if not foods:
            return "skip" if w & {"awaaz", "awaz", "आवाज", "sound", "noise", "शोर"} else None
        if "plan" in w or "laterblend" in w:
            return None
        if foods == {"onion"}:
            return "mixerOnion"
        if foods == {"ginger", "garlic"}:
            return "mixerGingerGarlic"
        if foods == {"otherfood"}:
            return "mixerOther"
        return None
    if "gravy" in w:
        if "laterblend" in w or {"grind", "plan"} <= w:
            return "planBlend" if "neg" not in w or "अभी" in w or "abhi" in w else None
        if "pan" not in w and not w & {"neg", "onion"} and (
            "blended" in w or ("grind" in w and "done" in w) or "paste" in w and "done" in w
        ):
            return "doneBlend"
    rest = {"rest", "gravy"} <= w
    if rest and len(nums) == 2 and (w & {"aside", "garnish"}):
        nums = [(i, n) for i, n in nums if i < t.index("rest")]
    if len(nums) == 1:
        i, n = nums[0]
        if 0 < n < 100 and int(n) == n:
            count = str(int(n))
            if "aside" in w or ("garnish" in w and rest):
                return ("split " if rest else "reserve ") + count
            if "onion" in w and not w & {"pan", "garnish", "gravy", "plan", "pieces", "added"}:
                if "total" in w or "onion" in t[i+1:i+4] or t[i-1:i] == ["onion"]:
                    return "total " + count
    if rest and not w & {"neg", "plan", "aside", "garnish"}:
        return "remainder"
    if "plan" in w:
        return "skip" if "pan" in w else None
    forms = w & {"slices", "cubes", "pieces", "paste", "chop"}
    forms -= {x for x, y in zip(t, t[1:]) if y == "neg"}
    if "garnish" in w and "gravy" not in w:
        if {"slices", "thin"} <= w and "slices" in forms:
            return "garnishThin"
        if "chop" in forms and "slices" not in forms:
            return "garnishChopped"
        return None
    if "onion" in w and w & {"pan", "gravy"}:
        specific = forms & {"paste", "cubes", "slices"}
        if len(specific) == 1:
            return next(iter(specific))
        if not specific and forms:
            return "pieces"
        if not forms and "pan" in w and "neg" not in w and (
            "added" in w or "done" in w and w & {"daal", "dal", "डाल", "add", "gaye", "गए", "गये"}
        ):
            return "pan"
    return None


def _halwa(t, w, nums):
    if len(nums) == 1:
        i, n = nums[0]
        unit = t[i+1:i+2]
        if unit == ["spoon"] and "ghee" in w and 0 < n < 100:
            return f"ghee {n:g}"
        if "carrot" in w and unit in (["kg"], ["gram"]):
            value = n / 1000 if unit == ["gram"] else n
            if 0 < value < 100:
                return f"carrots {value:g}"
    if "milk" in w:
        if "plan" in w or w & {"tab", "jab", "जब", "तब", "after", "until", "बाद", "baad"}:
            if {"water", "dry"} <= w:
                return "waterGone"
            if "soft" in w:
                return "soft"
            if "plan" in w:
                return "planMilk"
        if "neg" not in w and ("added" in w or ("done" in w and w & {"daal", "dal", "डाल", "add"})):
            return "doneMilk"
    if "sugar" in w and "milk" not in w:
        if "plan" in w or "neg" in w:
            return "skip"
        if "added" in w or ("done" in w and w & {"daal", "dal", "डाल", "add"}):
            return "sugarAdded"
    return None
