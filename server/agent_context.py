"""What the Strands agent sees for one turn: system prompt, context and output schema (T21).

server/agent.py (T09) sends these to llama-server through Strands LlamaCppModel:
- SYSTEM_PROMPT as the system message;
- user_message(state, utt) as the one user message;
- response_schema(state) as the json_schema parameter, so decoding can only produce one of the
  five owner operations, with entry_id and question_id limited to ids that exist (D-016, D-018).

The model output then goes to adapter.from_model, which checks quotes, amounts and ids again.
Nothing here writes state.
"""

from __future__ import annotations

import copy
import json
from functools import cache
from pathlib import Path
from typing import Any

from server.contracts import SessionState, Utterance, entry_id_for

SCHEMA_PATH = Path(__file__).resolve().parent.parent / "references/contracts/proposal.schema.json"
_LIVE = ("open", "asked")

# Examples use other dishes on purpose: fixture sentences and expected results must never reach
# the model (owner DELIVERY.md M1).
SYSTEM_PROMPT = """\
You turn one sentence spoken by a home cook into exactly one JSON operation for a live recipe.
The cook speaks Hindi, English or Hinglish, in Latin or Devanagari script. Reply with JSON only.

Operations:
- add: the sentence adds an ingredient or a step. phase is "completed" for something already
  done ("daala", "daal diya", "bhuna"), "instruction" for an imperative ("daalo", "bhuno"),
  "planned" for future intent ("daalenge"). Put the cook's own words for the amount in
  amount_text ("aadha", "teen chaar", "thoda") and the household unit in unit ("chamach",
  "katori"). Leave amount_text and unit out when the cook did not say them. If the cook states
  when to do it ("jab ... tab ..."), put those words in cue_text.
- correct: the sentence fixes the amount of an existing entry ("ek nahi, aadha chamach").
  entry_id must be one of the listed entries. Use the entry the cook names; if the cook names
  the old amount, pick the entry with that amount. A new imperative with an amount ("Ab teen
  chamach tel daalo") is an add, not a correct.
- answer: the sentence answers the open question. cue_text is the cook's own words that tell
  how to know the moment. Only use question_id values that are listed.
- clarify: the sentence could mean two different things that change the recipe (two entries
  could be meant, or "dahi" versus "dhai"). Give a short reason.
- no_change: nothing to record. Use it for negation ("mat daalna", "nahi daala"), hypotheticals
  ("agar ... hota"), chit-chat, unfinished fragments and dish titles without a cooking step.

Rules:
- quote is copied exactly from the sentence: the shortest part that supports the operation.
- Never invent an amount, a unit, a time or a cue. Never convert units. Unknown stays out.
- Never record something from a question the app asked; only the cook's words count.

Examples (other dishes):
Sentence: "Teen chamach tel garam kiya." -> {"op":"add","quote":"Teen chamach tel garam kiya",
"action":"garam karna","phase":"completed","ingredient":"tel","amount_text":"teen",
"unit":"chamach"}
Entries: e1 namak "ek" chamach. Sentence: "Namak ek nahi, aadha chamach tha." ->
{"op":"correct","quote":"Namak ek nahi, aadha chamach tha","entry_id":"e1",
"amount_text":"aadha","unit":"chamach"}
Sentence: "Haldi mat daalna." -> {"op":"no_change","quote":"Haldi mat daalna",
"reason":"negation"}
"""


@cache
def _base_schema() -> dict[str, Any]:
    data: dict[str, Any] = json.loads(SCHEMA_PATH.read_text(encoding="utf-8"))
    return data


def entries(state: SessionState) -> list[dict[str, Any]]:
    """The recipe as the model sees it: entry ids eN, never internal step ids."""
    out = []
    for s in state.steps:
        item: dict[str, Any] = {"entry_id": entry_id_for(s.id), "action": s.action,
                                "phase": s.phase}
        for key in ("ingredient", "amount_text", "unit", "cue_text"):
            val = getattr(s, key)
            if val is not None:
                item[key] = val
        out.append(item)
    return out


def open_questions(state: SessionState) -> list[dict[str, Any]]:
    out = []
    for q in state.questions:
        if q.status in _LIVE:
            item: dict[str, Any] = {"question_id": q.id, "kind": q.kind, "text": q.text}
            if q.target_step_id:
                item["about_entry"] = entry_id_for(q.target_step_id)
            out.append(item)
    return out


def user_message(state: SessionState, utt: Utterance) -> str:
    context = {
        "dish": state.dish,
        "entries": entries(state),
        "open_questions": open_questions(state),
        "sentence": utt.text,
    }
    return json.dumps(context, ensure_ascii=False)


def response_schema(state: SessionState) -> dict[str, Any]:
    """The owner schema with ids narrowed to what exists now.

    "correct" disappears when there are no entries and "answer" when no question is open, so
    the model cannot even emit a target that does not exist.
    """
    schema = copy.deepcopy(_base_schema())
    entry_ids = [entry_id_for(s.id) for s in state.steps]
    question_ids = [q.id for q in state.questions if q.status in _LIVE]
    branches = []
    for branch in schema["oneOf"]:
        props = branch["properties"]
        op = props["op"]["const"]
        if op == "correct" and not entry_ids:
            continue
        if op == "answer" and not question_ids:
            continue
        if "entry_id" in props:
            if entry_ids:
                props["entry_id"] = {"enum": entry_ids}
            else:
                del props["entry_id"]  # optional on clarify
        if "question_id" in props:
            props["question_id"] = {"enum": question_ids}
        branches.append(branch)
    schema["oneOf"] = branches
    schema.pop("$schema", None)
    return schema


def bounded(state: SessionState, utt: Utterance) -> SessionState:
    """Reserve space for the current step, live questions and earlier named candidates."""
    from server.lexicon import tokens

    words = set(tokens(utt.text))
    questions = [q for q in state.questions if q.status in _LIVE][-2:]
    targets = {q.target_step_id for q in questions}
    named = [s for s in state.steps if s.ingredient in words or s.id in targets]
    ids = {s.id for s in named[-8:] + state.steps[-4:]}
    steps = [s.model_copy(update={"cue_text": s.cue_text[:96] if s.cue_text else None})
             for s in state.steps if s.id in ids]
    return state.model_copy(deep=True).model_copy(update={"steps": steps, "questions": questions})
