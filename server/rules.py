"""Deterministic Hinglish reading of one cook statement.

Used two ways (DECISIONS D-017): as an independent guard beside the Strands agent, and as the
labelled fallback when the agent is unavailable. It returns a Proposal or None (cannot decide).
It never writes state; reducer.apply decides.
"""

from __future__ import annotations

import re
from collections.abc import Callable
from dataclasses import dataclass

from server import lexicon as lx
from server.contracts import Phase, Proposal, Question, SessionState, Step, StepKind, Utterance

Make = Callable[..., Proposal]

_SPLIT = re.compile(r"(?<=[.?!।])\s+")
_DIGIT = re.compile(r"^\d{1,8}(?:\.\d{1,6})?$")
_COMMANDS = {"take", "add", "pour", "stir", "grate", "chop", "cut", "cook", "boil",
             "sauté", "saute"}
# A cook's question never records a step (AGENTS.md hard rule 5), and speech recognition often
# drops the "?". English openers exclude words that are also Hinglish: "do" alone means two, "is"
# means this, "are" is an interjection, and "can" alone can be a container ("can bhar").
_EN_QUESTION = re.compile(
    r"^(?:should|shall|does|did|(?:do|can|could|may|will)\s+(?:i|we|you)|is\s+it|are\s+(?:we|you)"
    r"|how\s+(?:much|many|long|do|should)|what|which|where|why)\b"
)
# Hindi question words count only with a modal ending ("doodh kab daalna hai"), so a statement
# such as "pata nahi kitna ghee daala" still records the addition.
_HI_QWORDS = {"kab", "kitna", "kitni", "kitne", "kaise", "kaun", "kaunsa", "kaunsi", "kahan",
              "kyun", "kyon", "कब", "कितना", "कितनी", "कितने", "कैसे", "कौन", "कौनसा", "कौनसी",
              "कहाँ", "क्यों"}
_MODAL_END = {"hai", "hain", "chahiye", "है", "हैं", "चाहिए"}
# First-person "shall I ..." forms: "ghee daal doon", "दूध डाल दूँ".
_ASK_END = {"doon", "dun", "daalun", "daaloon", "dalun", "karun", "karoon", "दूँ", "दूं",
            "डालूँ", "डालूं", "करूँ", "करूं"}


def _is_question(text: str, norm: str, raw: list[str], toks: list[str]) -> bool:
    return (text.endswith(("?", "？")) or toks[-1] == "kya" or toks[0] == "kya"
            or bool(_EN_QUESTION.match(norm)) or raw[-1] in _ASK_END
            or (bool(set(raw) & _HI_QWORDS) and raw[-1] in _MODAL_END))


# Speech transcripts can omit apostrophes. Match whole contractions before splitting
# commands so a negation still covers the second verb in "shouldn't add milk and stir".
_EN_NEGATED = re.compile(
    r"\b(?:never|not|without|no|avoid|skip|cannot|"
    r"(?:don|doesn|didn|haven|hasn|hadn|isn|aren|wasn|weren|can|won|wouldn|"
    r"shouldn|couldn|mustn|needn|mightn|shan|ain)['’]?t)\b", re.I
)
_CLAUSE = re.compile(
    r"(?:,\s*|\s+(?:and|then|and then)\s+)(?=(?:now |then )?(?:add|pour|stir|grate|chop|"
    r"cut|cook|boil|sauté|saute)\b)", re.I
)
_DISH_LEAD = {"aaj", "dekho", "haan", "han", "toh", "to", "accha", "acha", "achha", "ji", "chalo"}
_PROGRESSIVE = {"rahe", "rahi", "raha", "rahen", "rahin"}
_UNITS = set(lx.UNITS.values())
_INGREDIENTS = set(lx.INGREDIENTS.values())
_ADD = set(lx.ADD_VERBS.values())
_COOK = set(lx.COOK_VERBS.values())
_PREP = set(lx.PREP_VERBS.values())
_FILLER = {"hi", "hee", "sirf", "toh", "to", "bas", "ki", "ka", "ke"}
_QUAL = {"thoda", "thodi", "thode", "zara", "kuch", "halka", "halki", "andaaz"}
_SENSORY = {"sukh", "sookh", "sookhe", "sukhe", "naram", "golden", "sunhera", "sunehra", "rang",
            "khushboo", "dikhe", "dikh", "lage", "lagta", "raasta", "wapas", "waapas", "gaadha",
            "pighal", "soft", "नरम", "chamakne", "kadak"}
_PAST_WORDS = {"daala", "daali", "daale", "dala", "dali", "diya", "diye", "liya", "li", "liye",
               "kiya", "ki", "bhuna", "bhuni", "pakaya", "dalaa"}
_RETRO = {"jo", "pehle", "woh", "tha", "thi", "the"}
_DEV_FUTURE = ("ेंगे", "ेंगी", "ूंगा", "ूंगी", "ोगे", "ेगा", "ेगी")
_DEV_SKIP = ("पता नहीं", "नहीं पता", "याद नहीं")
_LIVE = ("open", "asked")


@dataclass
class Amount:
    qty: float | None
    qty_max: float | None
    text: str | None
    unit: str | None
    start: int
    end: int  # exclusive


def _num(tok: str) -> float | None:
    if tok in lx.QTY_WORDS:
        return lx.QTY_WORDS[tok]
    if _DIGIT.match(tok):
        return float(tok)
    return None


def _amount_after(toks: list[str], raw: list[str], i: int) -> Amount | None:
    """Parse an amount starting at index i: [sava|paune] num [num] [filler] [unit]."""
    j, mod = i, 0.0
    if j < len(toks) and toks[j] in lx.QTY_MODIFIERS:
        mod, j = lx.QTY_MODIFIERS[toks[j]], j + 1
    if j >= len(toks):
        return None
    first = _num(toks[j])
    if first is None:
        return None
    qty, qmax, k = first + mod, None, j + 1
    if k < len(toks) and (second := _num(toks[k])) is not None and second > first:
        qmax, k = second, k + 1
    text = " ".join(toks[i:k])
    m = k
    while m < len(toks) and toks[m] in _FILLER:
        m += 1
    unit = None
    if m < len(toks) and toks[m] in _UNITS:
        unit, k = toks[m], m + 1
    return Amount(qty, qmax, text, unit, i, k)


def parse_amount(text: str, unit: str | None = None) -> Amount | None:
    """Parse a spoken amount on its own: "dhai" -> 2.5, "teen chaar" -> 3..4, "thodi" -> None."""
    toks = lx.tokens(text)
    raw = lx.normalize(text).split()
    if not toks or len(toks) != len(raw):
        return None
    # The model may separate the unit from a literal article, mixed number or range.
    # Require a full match so a longer amount cannot be reduced to its first number.
    if unit is not None and unit in _UNITS and toks[-1] not in _UNITS:
        toks.append(unit)
        raw.append(unit)
    full = _amount_before(toks, raw, len(toks))
    return full if full and full.start == 0 and full.end == len(toks) else None


def _amount_before(toks: list[str], raw: list[str], end: int, start: int = 0) -> Amount | None:
    """Find the amount that ends right before index end (the ingredient)."""
    k = end - 1
    unit = None
    if k > start and toks[k] == "of":
        k -= 1
    if k >= start and toks[k] in _UNITS:
        unit, k = toks[k], k - 1
    while k >= start and toks[k] in _FILLER:
        k -= 1
    if k < start:
        return None
    if k >= start + 2 and toks[k-1] in {"to", "se", "or", "ya", "या"}:
        lower, upper = _num(toks[k-2]), _num(toks[k])
        if lower is not None and upper is not None and lower < upper:
            return Amount(lower, upper, " ".join(raw[k-2:k+1]), unit, k-2, end)
    if k >= start + 3 and toks[k-2:k+1] == ["and", "a", "aadha"]:
        whole = _num(toks[k-3])
        if whole is not None:
            return Amount(whole + .5, None, " ".join(raw[k-3:k+1]), unit, k-3, end)
    if unit and toks[k] in {"a", "an"}:
        if k > start and toks[k - 1] == "aadha":
            return Amount(0.5, None, "half", unit, k-1, end)
        return Amount(1, None, toks[k], unit, k, end)
    if toks[k] in _QUAL:
        return Amount(None, None, toks[k], unit, k, end)
    if _num(toks[k]) is None:
        return None
    i = k
    if i - 1 >= start and _num(toks[i - 1]) is not None:
        i -= 1
    if i - 1 >= start and toks[i - 1] in lx.QTY_MODIFIERS:
        i -= 1
    amt = _amount_after(toks, raw, i)
    if amt is None:
        return None
    amt.unit = amt.unit or unit
    return amt


_FUT_SUFFIX = re.compile(r"(?:enge|engi|ega|egi|oge|unga|ungi|oonga|oongi)$")


def _future_canon(tok: str) -> str:
    """Map a future form to its canonical verb if the lexicon knows the stem.

    Example: daalenge -> daalna.
    """
    if not lx.is_future_verb(tok):
        return tok
    stem = _FUT_SUFFIX.sub("", tok)
    for cand in (stem + "o", stem + "na", stem):
        got = lx.tokens(cand)
        if got and got[0] in _ADD | _COOK | _PREP:
            return got[0]
    return tok


def primary_verb(toks: list[str]) -> tuple[str | None, StepKind]:
    """Normalize compound actions consistently in model proposals and spoken evidence."""
    rng = [_future_canon(t) for t in toks]
    if c := next((t for t in rng if t in _COOK), None):
        return c, "cook"
    if p := next((t for t in rng if t in _PREP), None):
        return p, "prep"
    if a := next((t for t in rng if t in _ADD), None):
        return a, "add"
    return None, "add"


def is_reserve_phrase(text: str) -> bool:
    return bool(re.search(r"(?<!\w)(?:अलग रख|alag rakh|set aside|reserve)(?:\s|$)",
                          lx.normalize(text)))


def _is_future(raw: list[str]) -> bool:
    return "will" in raw or any(lx.is_future_verb(w) or w.endswith(_DEV_FUTURE) for w in raw)


def _phase(toks: list[str], raw: list[str], future: bool) -> Phase:
    if future:
        return "planned"
    first = next((w for w in raw if w not in {"now", "then", "and", "please", "next"}), "")
    if first in _COMMANDS and not set(raw) & {"kar", "कर"}:
        return "instruction"
    verbs = _ADD | _COOK | _PREP
    for i, (t, w) in enumerate(zip(toks, raw, strict=True)):
        if w in {"लिए", "लिये"}:  # Past tense shares the polite imperative suffix.
            continue
        if t in verbs and i == len(raw) - 1 and w.endswith("ना"):
            return "instruction"
        if t in verbs and (w.endswith(("o", "ो", "िए", "ें", "िये", "एँ", "इए", "इये")) or
                           (i + 1 < len(raw) and raw[i + 1] in {"do", "dijiye", "dena"})):
            return "instruction"
    return "completed"


def _pending(state: SessionState) -> Question | None:
    live = [q for q in state.questions if q.status in _LIVE]
    return next((q for q in live if q.status == "asked"), live[0] if live else None)


def _answer_like(toks: list[str], raw: list[str]) -> bool:
    if _is_future(raw):
        return False
    return bool(set(toks) & _SENSORY) and not (
        set(toks) & lx.HYPOTHETICAL and not set(toks) & {"wapas", "raasta", "tab"}
    )


def _clean(text: str) -> str:
    return text.strip(" \t,.;:!?।")


def _cue_split(text: str, toks: list[str]) -> tuple[str | None, int, int]:
    """Return (cue text, main range lo, main range hi) for "jab" or a leading "... tab" clause."""
    if "jab" in toks:
        j = toks.index("jab")
        m = re.search(r"(?:^|\s)(?:jab|जब)\s+(?:tak\s+|तक\s+)?(.*)$", text, re.IGNORECASE)
        cue = _clean(m.group(1)) if m else None
        return cue or None, 0, j
    if "tab" in toks:
        t = toks.index("tab")
        if t > 0 and not any(x in _ADD | _COOK | _PREP for x in toks[:t]):
            m = re.search(r"^(.*?)\s+(?:tab|तब)(?:\s|$)", text, re.IGNORECASE)
            cue = _clean(m.group(1)) if m else None
            return cue or None, t + 1, len(toks)
    return None, 0, len(toks)


def _dish(toks: list[str]) -> str | None:
    """ "Aaj gajar ka halwa bana rahe hain" -> "gajar ka halwa", in either script."""
    for i, t in enumerate(toks[:-1]):
        if t == "bana" and toks[i + 1] in _PROGRESSIVE:
            words = list(toks[:i])
            while words and words[0] in _DISH_LEAD:
                words.pop(0)
            return " ".join(words) or None
    return None


class _ContinuedAdd(Utterance):
    """A literal measured phrase governed by the same explicit 'add' command."""


def _measured_list(command: str) -> list[str]:
    """Split only unambiguous additions with a separate amount AND unit per item."""
    start = re.match(r"(?:(?:now|then|please)\s+)?add\s+", command, re.I)
    if not start or re.search(r"\d\s*[/⁄]\s*\d|[¼½¾]|\d,\d", command):
        return [command]
    items = re.split(r",\s*(?:and\s+)?|\s+and\s+", command[start.end():], flags=re.I)
    if not 2 <= len(items) <= 12:
        return [command]
    seen = set()
    for item in items:
        tokens = lx.tokens(item)
        if len(tokens) not in (3, 4) or (len(tokens) == 4 and tokens[2] != "of"):
            return [command]
        if (tokens[1] not in _UNITS or tokens[-1] not in _INGREDIENTS
                or tokens[-1] in seen
                or (_num(tokens[0]) is None and tokens[0] not in {"a", "an"})):
            return [command]
        seen.add(tokens[-1])
    items[0] = command[:start.end()] + items[0]
    return items


def statements(state: SessionState, utt: Utterance) -> list[Utterance]:
    q = _pending(state)
    if q is not None and q.kind == "cue":
        raw = lx.normalize(utt.text).split()
        if _answer_like(lx.tokens(utt.text), raw):
            return [utt]
    parts = [p for p in (_SPLIT.split(utt.text.strip())) if _clean(p)]
    # Separate explicit commands while retaining the parent clip and literal quotes.
    # Never split away a condition or negation that may govern the entire sentence.
    pieces: list[tuple[str, bool]] = []
    for part in parts:
        if (_EN_NEGATED.search(part) or set(lx.tokens(part)) & (
            lx.NEGATION | lx.HYPOTHETICAL | {"if", "unless", "will", "would", "could",
                                            "might", "yesterday", "asked"}
        ) or part.endswith(("?", "？"))):
            pieces.append((part, False))
            continue
        for command in _CLAUSE.split(part):
            pieces.extend((piece, i > 0) for i, piece in enumerate(_measured_list(command)))
    if len(pieces) <= 1:
        return [utt]
    result = []
    for n, (text, continuation) in enumerate(pieces, start=1):
        item = utt.model_copy(update={"id": f"{utt.id}.{n}", "text": text,
                                      "segment_key": f"{utt.segment_key}.{n}"})
        result.append(_ContinuedAdd.model_validate(item.model_dump()) if continuation else item)
    return result


def join(fragment: Utterance, nxt: Utterance) -> Utterance:
    return nxt.model_copy(update={"text": f"{fragment.text.rstrip()} {nxt.text.lstrip()}",
                                  "start_ms": fragment.start_ms})


def _eligible_current(state: SessionState, unit: str | None) -> list[Step]:
    if not state.steps:
        return []
    cur = state.steps[-1]
    has_amount = cur.qty is not None or cur.amount_text is not None
    unit_ok = unit is None or cur.unit is None or cur.unit == unit
    return [cur] if has_amount and unit_ok else []


def propose(
    state: SessionState, utt: Utterance, fragment_ids: list[str] | None = None
) -> Proposal | None:
    text = utt.text.strip()
    base = {"utterance_id": utt.id, "base_revision": state.revision, "evidence_span": text,
            "evidence_ids": list(fragment_ids or []), "decided_by": "rules"}

    def mk(**kw: object) -> Proposal:
        return Proposal.model_validate({**base, **kw})

    if utt.source == "assistant":
        return mk(op="no_change", note="assistant")
    norm = lx.normalize(text)
    raw = norm.split()
    toks = lx.tokens(text)
    if not toks:
        return None
    # Quoted questions, another cook's habits and a previous batch are not
    # evidence of a change to this recipe, even when an amount is mentioned.
    words = set(raw)
    if words & {"poocha", "pucha", "पूछा", "asked"}:
        return mk(op="no_change", note="reported_question")
    if (words & {"padosan", "पड़ोसन", "neighbour", "neighbor"}
            and words & {"daalti", "dalti", "डालती", "adds"}):
        return mk(op="no_change", note="other_cook")
    if ("yesterday" in words or
            words & {"kal", "कल"} and words & {"tha", "thi", "the", "था", "थी", "थे"}):
        return mk(op="no_change", note="previous_batch")
    if re.search(r"(?:^|\s)मत(?:डाल|दाल|मिल)", text):
        return mk(op="no_change", note="negation")
    if (norm != "skip" and _EN_NEGATED.search(text)) or words & {
        "if", "unless", "would", "could", "might"
    }:
        return mk(op="no_change", note="conditional_or_negative")
    future = _is_future(raw)

    # 1. A pending question gets first claim on the statement.
    q = _pending(state)
    if q and (any(p in norm for p in lx.SKIP_PHRASES) or any(p in text for p in _DEV_SKIP)
              or norm in ("nothing else", "aur kuch nahi")):
        return mk(op="answer", question_id=q.id, note="skip")
    if q is not None and q.kind == "cue":
        if _answer_like(toks, raw) and not text.endswith("?"):
            return mk(op="answer", question_id=q.id, cue_text=_clean(text))
        if (q.status == "asked" and not q.pending_proposal_json and not future
                and not set(toks) & (_ADD | _PREP | _COOK | _INGREDIENTS | lx.NEGATION)
                and set(toks) & {"bas", "aisa", "itna", "jab", "thoda", "ऐसा", "बस", "इतना"}):
            return mk(op="answer", question_id=q.id, cue_text=text, note="candidate")
    if q is not None and q.kind == "clarify" and (res := _resolve(state, q, toks, mk)):
        return res

    # 2. Dish name.
    if (dish := _dish(toks)) and not any(t in _ADD | _COOK | _PREP for t in toks):
        return mk(op="add", dish=dish)

    # 3. A question from the cook records nothing ("... zaroori hai kya", "...?").
    if _is_question(text, norm, raw, toks):
        return mk(op="no_change", note="question")

    # 3b. Hypothetical speech never records anything.
    if any(t in lx.HYPOTHETICAL for t in toks):
        return mk(op="no_change", note="hypothetical")

    # 4. Repair: "<old> nahi <new>" or a leading "nahi, <new>".
    rep = _repair(state, toks, raw, mk)
    if rep is not None:
        return rep

    # 5. Unfinished repair ("Nahi, do nahi"): hold it for the next statement.
    if toks[-1] == "nahi" and (len(toks) == 1 or _num(toks[-2]) is not None) and \
            not any(t in _INGREDIENTS or t in _ADD for t in toks):
        return mk(op="no_change", note="fragment")

    # 6. Negated additions ("mat daalna", "bilkul nahi daala").
    if any(t in lx.NEGATION for t in toks):
        return mk(op="no_change", note="negation")

    # 7. Additions, instructions and plans.
    cue, lo, hi = _cue_split(text, toks)
    ing_i = next((i for i in range(lo, hi) if toks[i] in _INGREDIENTS), None)
    verb, kind = primary_verb(toks[lo:hi])
    if ing_i is None:
        return None
    # A compound list without separate instructions cannot be attached safely.
    if len(set(toks[lo:hi]) & _INGREDIENTS) > 1:
        return None
    if re.search(r"\d\s*[/⁄]\s*\d|[¼½¾]|\d,\d", text):
        return None
    amt = _amount_before(toks, raw, ing_i, lo)
    reserve = is_reserve_phrase(text)
    if reserve:
        verb, kind = "reserve", "prep"
    elif words & {"रख", "रखा", "रखी", "rakh", "rakha", "rakhi"}:
        return None
    if verb is None:
        if not amt or amt.start != lo or ing_i != hi - 1:
            return None
        verb = "daalna"
    if verb == "lena" and not amt:
        return None
    fields = {"ingredient": toks[ing_i], "action": verb, "step_kind": kind,
              "qty": amt.qty if amt else None, "qty_max": amt.qty_max if amt else None,
              "amount_text": amt.text if amt else None, "unit": amt.unit if amt else None,
              "phase": _phase(toks, raw, future), "cue_text": cue}
    if isinstance(utt, _ContinuedAdd) or (reserve and norm.startswith(("set aside ", "reserve "))):
        fields["phase"] = "instruction"
    last = state.steps[-1] if state.steps else None
    if last is not None and fields["phase"] == "completed" and last.phase == "completed" and \
            (last.ingredient, last.qty, last.unit) == (fields["ingredient"], fields["qty"],
                                                       fields["unit"]):
        # Same amount of the same thing again: another addition, or the same one repeated?
        phrase = " ".join(str(x) for x in (amt.text if amt else None, fields["unit"],
                                           fields["ingredient"]) if x)
        return mk(op="clarify", note="repeat", target_step_id=last.id,
                  clarify_text=f"{phrase} phir se daala, ya wahi baat dobara boli?".capitalize(),
                  clarify_options=["phir se", "wahi"], **fields)
    return mk(op="add", transition=any(t in lx.TRANSITION for t in toks), **fields)


def _repair(state: SessionState, toks: list[str], raw: list[str], mk: Make) -> Proposal | None:
    for i, t in enumerate(toks):
        if t != "nahi":
            continue
        nxt = i + 1
        while nxt < len(toks) and toks[nxt] in _FILLER:
            nxt += 1
        dahi = nxt < len(toks) and toks[nxt] == "dahi" and \
            (nxt + 1 >= len(toks) or toks[nxt + 1] in _UNITS)
        new = None if dahi else _amount_after(toks, raw, nxt)
        if new is not None and new.end < len(toks) and toks[new.end] == "nahi":
            continue  # "do nahi": that amount is the old value, not the new one
        if new is None and not dahi:
            continue
        before = [x for x in toks[:i] if x not in _FILLER and x != "nahi"]
        bare = not before
        old = _amount_before(toks, raw, i) if i > 0 else None
        named = next((x for x in toks if x in _INGREDIENTS and x != "dahi"), None)
        verb_before = any(x in _ADD for x in toks[:i])
        retro = any(x in _RETRO for x in toks[:i])

        if dahi:
            unit = toks[nxt + 1] if nxt + 1 < len(toks) else None
            candidates = state.steps if named else _eligible_current(state, unit)
            same = [s for s in candidates if s.qty is not None and (not named or
                    s.ingredient == named) and (not unit or not s.unit or s.unit == unit)]
            if len(same) != 1:
                return mk(op="clarify", clarify_text="Dhai ya dahi? Phir se bata dijiye.")
            ing = same[0].ingredient
            phrase = " ".join(x for x in ("Dhai", unit, ing) if x)
            return mk(op="clarify", clarify_text=f"{phrase}, ya dahi?",
                      clarify_options=["dhai", "dahi"], ingredient=ing, qty=2.5,
                      amount_text="dhai", unit=unit,
                      target_step_id=same[0].id)
        if new is None:
            continue
        # Inline self-repair inside a new addition: "Do chamach ghee daala, nahi dhai chamach."
        if old is None and not bare and verb_before and not retro and named:
            return mk(op="add", ingredient=named, action="daalna", step_kind="add",
                      qty=new.qty, qty_max=new.qty_max, amount_text=new.text,
                      unit=new.unit, phase="completed")
        if named:
            cands = [s for s in state.steps if s.ingredient == named
                     and (not new.unit or not s.unit or s.unit == new.unit)]
            if old is not None and old.qty is not None:
                matching = [s for s in cands if s.qty == old.qty]
                cands = matching
        elif old is not None:
            cands = [s for s in _eligible_current(state, new.unit) if s.qty == old.qty]
        else:
            cands = _eligible_current(state, new.unit)
        fields = {"qty": new.qty, "qty_max": new.qty_max, "amount_text": new.text,
                  "unit": new.unit}
        if len(cands) == 1:
            return mk(op="correct", target_step_id=cands[0].id, **fields)
        if len(cands) > 1:
            ing = named or "ghee"
            return mk(op="clarify", clarify_text=f"Shuru wala {ing} ya baad wala?",
                      clarify_options=[c.id for c in cands], ingredient=named, **fields)
        phrase = " ".join(x for x in (new.text, new.unit) if x)
        return mk(op="clarify", clarify_text=f"{phrase} kis cheez ka tha?".capitalize(),
                  ingredient=named, **fields)
    return None


def _resolve(state: SessionState, q: Question, toks: list[str], mk: Make) -> Proposal | None:
    """Turn a reply to a clarify question into the pending correction."""
    if not q.pending_proposal_json:
        return None
    pend = Proposal.model_validate_json(q.pending_proposal_json)
    fields: dict[str, object] = {
        "qty": pend.qty, "qty_max": pend.qty_max, "amount_text": pend.amount_text,
        "unit": pend.unit, "question_id": q.id,
        "evidence_ids": [pend.utterance_id, *pend.evidence_ids],
    }
    if set(toks) & (_INGREDIENTS | lx.HYPOTHETICAL) - {pend.ingredient}:
        return None
    if q.options == ["phir se", "wahi"]:
        again = {"ingredient": pend.ingredient, "action": pend.action,
                 "step_kind": pend.step_kind, "phase": pend.phase, "cue_text": pend.cue_text}
        if any(t in toks for t in ("phir", "dobara", "aur", "fir")):
            return mk(op="add", **fields, **again)
        if any(t in toks for t in ("wahi", "same", "ek", "nahi")):
            return mk(op="no_change", note="repeat", question_id=q.id)
        return None
    if q.options == ["dhai", "dahi"]:
        if "dhai" in toks:
            cands = [s for s in state.steps
                     if s.ingredient == pend.ingredient and s.qty is not None]
            if len(cands) == 1:
                return mk(op="correct", target_step_id=cands[-1].id, **fields)
        return None
    target = None
    if any(t in toks for t in ("shuru", "pehla", "pehle", "pehli", "first")):
        target = q.options[0] if q.options else None
    elif any(t in toks for t in ("baad", "doosra", "dusra", "doosri", "second", "last")):
        target = q.options[-1] if q.options else None
    if target is None:
        return None
    return mk(op="correct", target_step_id=target, **fields)
