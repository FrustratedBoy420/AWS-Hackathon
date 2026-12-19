"""Small, deterministic example of Miraaz's three graph algorithms. Python 3.10+."""
from collections import defaultdict, deque
from copy import deepcopy
from graphlib import TopologicalSorter
import json
import sqlite3

# Compiled, illustrative method templates. Every signature represents a local
# equivalence decision, not a universal claim about how different cuts cook.
# Change a cue or dependency below to see the candidates form separate groups.
ROUTES = [
    ("gravy", "Slices", "Pieces", "Soften pieces", "Cook base", "Blend", "smooth"),
    ("gravy", "Cubes", "Pieces", "Soften pieces", "Cook base", "Blend", "smooth"),
    ("gravy", "Paste", "Paste", "Grind first", "Cook paste", "Combine", "smooth"),
    ("garnish", "Thin slices", "Thin slices", "Separate strands", "Fry strands", "Drain", "crisp strands"),
    ("garnish", "Chopped", "Chopped", "Chop small", "Fry bits", "Drain", "crisp bits"),
]


def project(role, rows=ROUTES):
    """Retrieve a relevant method set, then group by the next three steps and cue."""
    groups = defaultdict(list)
    for lot, candidate, label, a, b, c, cue in rows:
        if lot == role:
            groups[(a, b, c, cue)].append((candidate, label))
    paths, options, deferred = [], [], []
    for sig, members in groups.items():
        label = members[0][1]
        if len(members) == 1 and sum(row[2] == label and row[0] == role for row in rows) > 1:
            label = members[0][0]
        options.append(label)
        if len(members) > 1:
            deferred.append([m[0] for m in members])
        for candidate, _ in members:
            paths.append(dict(lot=role.title(), candidate=candidate, group=label,
                              actions=" → ".join(sig[:3]), cue=sig[3]))
    return dict(paths=paths, options=options, deferred=deferred)


# Inputs use a different namespace from derived nodes. The graph below records
# data dependencies, not the chronological order of narration.
VALID = {
    "count": int, "heard": (True,), "in_pan": (True,), "reserved": int, "remainder": (True,),
    "mixer_for": ("ginger-garlic", "onions", "other"),
    "gravy_form": ("pieces", "slices", "cubes", "paste", "other"),
    "garnish_cut": ("thin slices", "chopped", "other"),
    "blend_stage": ("planned", "done")
}
PARENTS = {
    "total": ("count",),
    "portions": ("total", "reserved", "remainder"),
    "mixer": ("heard", "mixer_for"),
    "gravy": ("portions", "in_pan", "gravy_form", "mixer"),
    "garnish": ("portions", "garnish_cut"),
    "blend": ("blend_stage",),
    "steps": ("total", "gravy", "garnish", "blend", "in_pan", "mixer"),
    "question": ("gravy", "garnish"),
    "paths": ("gravy", "garnish"),
}
ORDER = tuple(TopologicalSorter(PARENTS).static_order())  # Raises on a dependency cycle.
CHILDREN = defaultdict(list)
for child, parents in PARENTS.items():
    for parent in parents:
        CHILDREN[parent].append(child)


def replay_order(roots):
    """Breadth-first discovery, then topological order over the affected nodes."""
    queue = deque(roots)
    seen = set(queue)
    while queue:
        for child in CHILDREN[queue.popleft()]:
            if child not in seen:
                queue.append(child)
                seen.add(child)
    return [key for key in ORDER if key in seen and key in PARENTS]


def branch(role, qty, known, possible_mixer=False):
    if known:
        detail = "Cook confirmed the preparation."
        if known == "pieces":
            detail = "The exact cut can wait."
        return dict(qty=qty, status="confirmed", options=[known.capitalize()],
                    cut="deferred" if known == "pieces" else known, detail=detail)
    if (role == "garnish" and not qty) or (role == "gravy" and qty == 0):
        return dict(qty=qty, status="pending", options=[], cut="unknown",
                    detail="No separate portion reported.")
    pool = project(role)
    status = "active" if len(pool["options"]) > 1 else "deferred" if pool["options"] else "pending"
    cut = "deferred" if pool["deferred"] else "open"
    if role == "garnish":
        detail = "The cut changes the finished texture. Ask how it was cut."
    elif possible_mixer:
        detail = "The mixer could fit the paste route. Its contents are unknown."
    else:
        detail = "Both forms remain possible. Slices and cubes share one working path."
    return dict(qty=qty, status=status, options=pool["options"], cut=cut, detail=detail,
                deferred=pool["deferred"], representative=[g[0] for g in pool["deferred"]],
                wake_on=["new_role","texture_required","direct_confirmation"] if pool["deferred"] else [])


def compute(key, s):
    if key == "total":
        return s["count"]
    if key == "portions":
        total, kept = s["total"], s["reserved"]
        if total is not None and kept is not None and kept > total:
            raise ValueError("More onions reserved than reported. Check the split.")
        in_gravy = None
        if s["remainder"] and total is not None and kept is not None:
            in_gravy = total - kept
        return {"gravy": in_gravy, "garnish": kept}
    if key == "mixer":
        return {"ginger-garlic": "Ginger & garlic", "onions": "Onions",
                "other": "Other ingredients"}.get(s["mixer_for"],
                "Heard, unassigned" if s["heard"] else "No sound yet")
    if key == "gravy":
        if s["portions"]["gravy"] == 0 and s["in_pan"]:
            raise ValueError("No onions remain for the reported pan action.")
        if not s["in_pan"] and not s["gravy_form"] and not s["remainder"]:
            return dict(qty=None, status="pending", options=[], cut="unknown",
                        detail="Waiting for a gravy action.")
        return branch("gravy", s["portions"]["gravy"], s["gravy_form"],
                      s["mixer"] == "Heard, unassigned")
    if key == "garnish":
        return branch("garnish", s["portions"]["garnish"], s["garnish_cut"])
    if key == "blend":
        return s["blend_stage"] or "unknown"
    if key == "question":
        if s["garnish"]["status"] == "active":
            return "Birista ke liye pyaaz kaise kaate the?"
        if s["gravy"]["status"] == "active":
            return "Gravy mein daalne se pehle pyaaz kaise tayyar kiye the?"
        return None
    if key == "paths":
        return [p for role in ("gravy", "garnish") if s[role]["status"] != "pending"
                for p in project(role)["paths"]]
    if key == "steps":
        # Build from confirmed evidence only. Reference actions are never copied.
        result = []
        if s["total"] is not None:
            result.append(f"Start with {s['total']} onion{'s' if s['total'] != 1 else ''}.")
        for role in ("garnish", "gravy"):
            node = s[role]
            if node["status"] == "pending":
                continue
            q = node["qty"]
            amount = ("onions (amount open)" if q is None else f"{q} onion" + ("s" if q != 1 else ""))
            form = node["options"][0].lower() if node["status"] == "confirmed" else "preparation open"
            if role == "garnish":
                result.append(f"Reserve {amount} for birista · {form}.")
            else:
                verb = "Add to the pan" if s["in_pan"] else "For the gravy"
                result.append(f"{verb} · {amount} · {form}.")
        if s["mixer"] == "Ginger & garlic":
            result.append("The mixer was used for ginger and garlic.")
        if s["blend"] == "done":
            result.append("Blend the gravy.")
        return result
    raise KeyError(key)


class Session:
    """One writer and one onion lot. SQLite stores validated, typed operations."""
    def __init__(self, path=":memory:"):
        self.db = sqlite3.connect(path, check_same_thread=False)
        self.db.execute("CREATE TABLE IF NOT EXISTS log (n INTEGER PRIMARY KEY, id TEXT UNIQUE, data TEXT)")
        self.state = dict.fromkeys(VALID)
        for k in ORDER:
            if k in PARENTS:
                self.state[k] = compute(k, self.state)
        self.owners, self.events = {}, {}
        for (data,) in self.db.execute("SELECT data FROM log ORDER BY n"):
            self.apply(json.loads(data), persist=False)

    def apply(self, event, persist=True):
        e = deepcopy(event)
        eid = e["id"]
        if eid in self.events:
            if self.events[eid] != e:
                raise ValueError("Conflicting ID")
            return self.snapshot()
        if not isinstance(eid, str) or not eid or not isinstance(e["quote"], str) or not e["quote"].strip():
            raise ValueError("Missing evidence")
        facts = e["facts"]
        replaces = e.get("replaces", {})
        if not isinstance(facts, dict) or not isinstance(replaces, dict) or not set(replaces) <= set(facts):
            raise ValueError("Invalid patch")
        if e.get("kind", "cook") == "sound":
            if facts != {"heard": True}:
                raise ValueError("An acoustic event cannot establish what was ground.")
        elif e.get("kind", "cook") != "cook" or "heard" in facts:
            raise ValueError("Only final cook claims and a labelled sound are accepted.")
        rev = len(self.events)
        if e.get("base", rev) != rev:
            raise ValueError("Stale revision. Re-extract against the latest snapshot.")
        next_state, owners = self.state.copy(), self.owners.copy()
        for k, v in facts.items():
            if k not in VALID:
                raise ValueError("Unsupported field: " + k)
            spec = VALID[k]
            if spec is int:
                if type(v) is not int or v < 1:
                    raise ValueError("Use positive whole onion counts, or leave the count open.")
            elif not any(type(v) is type(choice) and v == choice for choice in spec):
                raise ValueError("Unsupported value for " + k)
            if k in replaces and (k not in owners or replaces[k] != owners[k]):
                raise ValueError("Correction targets a stale fact.")
            progress = k == "blend_stage" and next_state[k] == "planned" and v == "done"
            if k in owners and next_state[k] != v and not progress and k not in replaces:
                raise ValueError("Ambiguous contradiction. Ask the cook or name the earlier claim.")
            next_state[k], owners[k] = v, eid
        order = replay_order(facts)
        changed = []
        for k in order:
            value = compute(k, next_state)
            if value != self.state[k]:
                changed.append(k)
            next_state[k] = value
        if persist:
            with self.db:
                self.db.execute("INSERT INTO log VALUES (?,?,?)",
                                (rev+1, eid, json.dumps(e, ensure_ascii=False)))
        self.state, self.owners = next_state, owners
        self.events[eid] = e
        return self.snapshot(changed, order)

    def snapshot(self, changed=(), recomputed=()):
        history = list(self.events.values())
        last = history[-1] if history else {}
        visible = {k: self.state[k] for k in PARENTS if k != "portions"}
        visible.update(rev=len(history), quote=last.get("quote", ""), changed=list(changed),
                       recomputed=list(recomputed), sources=self.owners,
                       title=last.get("title", "Listening for the first onion"),
                       why=last.get("why", "Only final, supported claims enter the recipe."),
                       evidence=[dict(id=e["id"],quote=e["quote"],kind=e.get("kind","cook")) for e in history])
        return deepcopy(visible)

    def close(self):
        self.db.close()


def sample(alternate=False):
    rows = [
        ("Butter chicken ke liye chaar pyaaz liye hain.", {"count":4},
         "Start with one batch", "Four onions are confirmed. Their preparation and allocation are still unknown."),
        ("[Mixer motor · simulated sound]", {"heard":True},
         "Keep the sound unassigned", "A motor sound does not identify an ingredient. Keep this observation separate from Dadi’s statements."),
        ("Gravy ke liye pyaaz pan mein daal diye.", {"in_pan":True},
         "Two methods fit", "Pieces cook before blending. Paste is ground before it enters the pan. The exact cut can wait if both cuts follow the same next steps."),
        ("Ek pyaaz pehle hi birista ke liye rakha tha. Baaki teen gravy mein gaye.",
         {"reserved":1, "remainder":True},
         "Split the batch before the pan", "This detail arrived late. Reserve one onion before the pan step and assign the other three to gravy. Only the garnish needs a cut decision now."),
        ("Birista wala pyaaz patla, lamba kaata tha.", {"garnish_cut":"thin slices"},
         "Resolve the garnish", "The thin slices belong to the one reserved onion. The three gravy onions can still be pieces or paste."),
        (("Gravy ke pyaaz mixer mein pees ke paste hi pan mein daala tha.",
          {"mixer_for":"onions","gravy_form":"paste"}, "Confirm paste at entry",
          "Dadi explicitly says onion paste entered the pan. That direct statement settles the form. The mixer sound alone could not do this.")
         if alternate else
         ("Us mixer mein sirf adrak aur lehsun tha.", {"mixer_for":"ginger-garlic"},
          "Withdraw the mixer clue", "Remove the tentative link to onion paste. The sound belonged to ginger and garlic. Neither onion form is proven. The garnish stays intact.")),
        (("Gravy mein teenon pyaaz ka paste hi tha.", {"gravy_form":"paste"},
          "Keep the same method", "Repeated confirmation does not create another three onions. The earlier statement remains in the history.")
         if alternate else
         ("Gravy wale pyaaz cubes mein kaat ke pan mein daale the.", {"gravy_form":"cubes"},
          "Resolve the gravy", "Direct evidence establishes diced onions at pan entry. Retire the paste route for this portion. The garnish cut is untouched.")),
        ("Ab gravy peesenge.", {"blend_stage":"planned"},
         "An intention is still open", "The cook plans to blend the gravy. No completed blending instruction is added yet."),
        ("Gravy pees li.", {"blend_stage":"done"},
         "Keep the earlier preparation", "The gravy is now blended. That later transformation cannot rewrite the form in which the onions first entered the pan."),
    ]
    kitchen, frames = Session(), []
    for i,(quote,facts,title,why) in enumerate(rows,1):
        frames.append(kitchen.apply(dict(id=f"e{i}",quote=quote,facts=facts,title=title,why=why,
                                         kind="sound" if i==2 else "cook")))
    kitchen.close()
    return frames


if __name__ == "__main__":
    for f in sample():
        print(f["rev"], f["quote"], "→", f["changed"])
