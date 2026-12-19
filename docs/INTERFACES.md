# Miraaz module interfaces (contract v2)

v2 (20 Dec, 02:00 IST) aligns with the owner pack (`TECHNICAL.md`, `PRD.md`, `references/contracts/`):
- A step has a `phase`: completed ("daala"), instruction ("daalo"), planned ("daalenge"). It replaces `status`.
- `amount_text` keeps the amount as spoken ("dhai", "teen chaar", "thodi"). `qty` is the parsed value or None. Halves and quarters are exact in float, so no rationals are needed.
- One ingredient entry per step. The model sees entry ids `eN` for step `sN` (`entry_id_for`, `step_id_for`).
- The Strands agent emits exactly the owner schema (`ModelProposal` types, from `references/contracts/proposal.schema.json`). `server/adapter.py` turns that into a `Proposal`.
- `Proposal.evidence_ids` carries extra utterance ids, for a held fragment joined with the next line.

Shared types are in `server/contracts.py`. This file defines who builds each module, what it must expose, and how modules talk. The orchestrator owns `server/contracts.py`, `fixtures/` and this file. Do not change them in a task branch. If you need a change, say so in your report.

## Who builds what

| Module | Task | Built by | Model | Depends on |
|---|---|---|---|---|
| `server/contracts.py`, `fixtures/*.json`, this file | T02a | Orchestrator | Opus | none |
| `server/lexicon.py` | T20 | Subagent | Haiku | none |
| `server/store.py` | T03a | Subagent | Sonnet | contracts |
| `server/cuepolicy.py` | T03b | Subagent | Sonnet | contracts |
| `server/app.py`, `server/fake_pipeline.py`, `web/*` | T04 | Subagent | Sonnet | contracts |
| `server/rules.py`, `server/reducer.py`, `server/adapter.py` | T02 | Orchestrator | Opus | contracts, lexicon |
| `server/pipeline.py` (real Pipeline) | T10a | Orchestrator | Opus | all of the above |
| `server/agent.py` (Strands) | T09 | Varun | Sonnet | contracts, Phase 0 runtime |
| `server/asr.py` (AudioSink) | T07 | Varun | Sonnet | contracts |

## Ground rules

- Use Python 3.13. Run tools with the venv interpreter: `D:\WORK_RELATED\03_Hackathons\AWSHackathon\AWS-Hackathon\.claude\worktrees\miraaz-design-build\.venv\Scripts\python.exe -m pytest -q` (also `-m ruff check .` and `-m mypy server`).
- Use only the standard library plus what is already in the venv: pydantic, fastapi, uvicorn, numpy, faster-whisper, strands-agents. Do not add dependencies.
- Use type hints on every function.
- Keep functions pure where the spec says pure: never mutate an input `SessionState`; work on `state.model_copy(deep=True)`.
- Never log raw transcript text at INFO level.
- Do not create `tests/__init__.py` or `tests/conftest.py`. Put shared test helpers inside your own test file.
- Only touch the files your task names, plus your own tests.

## server/lexicon.py (Haiku)

Pure data plus small helpers. Hindi words appear in Roman script with spelling variants, and in Devanagari (faster-whisper often outputs Devanagari for Hindi). Every lookup maps a variant to one canonical Roman token.

```python
def normalize(text: str) -> str            # NFC, lowercase, strip punctuation incl. "।" "," "." "?" "!", collapse spaces
def tokens(text: str) -> list[str]         # normalize, split, map each word through CANON; unknown words pass through
def is_future_verb(token: str) -> bool     # endings -enge -engi -enga -unga -ungi -oge -egi -ega (daalenge, daalungi)
CANON: dict[str, str]          # every variant (Roman and Devanagari) -> canonical token, built from the tables below
QTY_WORDS: dict[str, float]    # canonical: ek 1, do 2, teen 3, chaar 4, paanch 5, aadha 0.5, dedh 1.5, dhai 2.5
QTY_MODIFIERS: dict[str, float]  # sava +0.25, paune -0.25 (applied to the next number)
UNITS: dict[str, str]          # canonical units: chamach, katori, kilo, gram, litre, glass, cup, mutthi, chutki
INGREDIENTS: dict[str, str]    # canonical: ghee, gajar, doodh, cheeni, khoya, elaichi, kaju, badam, kishmish,
                               #   pyaaz, tamatar, paani, dahi, namak, haldi, mirch, adrak, lehsun
ADD_VERBS: dict[str, str]      # -> "daalna" (daal, daala, daali, daale, daalo, daalna, daal diya, dala, ...)
COOK_VERBS: dict[str, str]     # -> "bhunna", "pakana", "ubalna", "galana", "sukhana", "chalana"
PREP_VERBS: dict[str, str]     # -> "grate", "kaatna", "peesna", "bhigona"
NEGATION: set[str]             # nahi, nahin, mat (canonical tokens)
HYPOTHETICAL: set[str]         # agar, yadi
TRANSITION: set[str]           # ab, bas, phir
CUE_CONNECTORS: set[str]       # jab, tab, tak
SKIP_PHRASES: list[str]        # "pata nahi", "nahi pata", "yaad nahi", "chhodo", "skip"
```

Map Devanagari to the same canonical tokens, for example: दो do, ढाई dhai, डेढ़ dedh, आधा aadha, सवा sava, पौने paune, एक ek, तीन teen, चार chaar, पांच/पाँच paanch, चम्मच chamach, कटोरी katori, किलो kilo, घी ghee, गाजर gajar, दूध doodh, चीनी cheeni, प्याज pyaaz, टमाटर tamatar, पानी paani, दही dahi, डाला/डालो/डाल daal-family, भूनो/भून bhuno-family, नहीं nahi, मत mat, अगर agar, अब ab, बस bas, फिर phir, जब jab, तब tab, तक tak, था tha, थी thi, जो jo, वो/वह woh, पहले pehle. Keep `dahi` (curd) and `dhai` (2.5) as different tokens.

## server/store.py (Sonnet)

SQLite in WAL mode. One `Store` object per process; it serializes writes with a lock. Tables: `sessions`, `utterances`, `steps`, `revisions`, `questions` (fields as in contracts). `revisions` is insert-only.

```python
class Store:
    def __init__(self, path: str | Path) -> None            # ":memory:" allowed in tests
    def create_session(self, session_id: str, clips_allowed: bool) -> SessionState
    def add_utterance(self, utt: Utterance) -> bool          # False if segment_key already stored for that session
    def set_clip(self, utterance_id: str, clip_path: str) -> None
    def get_utterance(self, utterance_id: str) -> Utterance | None
    def commit(self, session_id: str, expected_revision: int, result: ApplyResult) -> bool
        # One transaction: if sessions.revision != expected_revision return False and write nothing.
        # Otherwise replace steps and questions with result.state's, append result.revisions,
        # set sessions.revision = result.state.revision and dish/stopped/pending fields.
    def save_state(self, state: SessionState) -> None        # for question status changes from cuepolicy (same CAS rule not needed)
    def load_state(self, session_id: str) -> SessionState
    def history(self, session_id: str, step_id: str | None = None) -> list[Revision]
    def list_sessions(self) -> list[SessionSummary]
    def stop_session(self, session_id: str) -> None          # sets stopped_at
```

Tests: create, add and dedupe utterances, commit with matching and stale revision, history order, reopen from a file path after closing (state and history identical), revisions never rewritten.

## server/cuepolicy.py (Sonnet)

Pure functions. One cue question at a time.

```python
def maybe_open(state_after: SessionState, proposal: Proposal, now_ms: int) -> Question | None
def due(state: SessionState, now_ms: int, last_speech_end_ms: int, quiet_ms: int = 3000,
        queued_finals: int = 0) -> Question | None
def expire_stale(state: SessionState, now_ms: int, timeout_ms: int = 30000) -> list[Question]
def expire_all(state: SessionState) -> list[Question]
def question_text(new_step: Step, prior_step: Step) -> str
```

v2 additions: `due` returns None while `queued_finals > 0` (never ask while a possible answer is still queued). `expire_stale` returns copies, marked "expired", of asked questions whose `asked_at_ms` is at least `timeout_ms` old (owner default 30 s after display).

`maybe_open` returns a new cue question (status "open", target = the newly added step, id = next free "qN") only if ALL hold:
1. `proposal.op == "add"`, `proposal.transition` is true, and `proposal.cue_text` is None.
2. The new step is the last step, and the step just before it exists and has `kind == "cook"`.
3. No question in the state has status "open" or "asked".
4. No earlier question (any status) already targets the new step.

`due` returns the open question with status "asked" and `asked_at_ms = now_ms` once `now_ms - last_speech_end_ms >= quiet_ms`. Otherwise None. It never returns a question that is already asked, answered, skipped or expired. `expire_all` returns copies of all open or asked questions with status "expired" (used on Stop).

`question_text` fills a Hinglish template from the two steps. Example for new step doodh (daalna) after gajar (bhunna): "Doodh daalne se pehle kaise pata chala ki gajar taiyaar thi?". For tamatar after pyaaz: "Tamatar daalne se pehle kaise pata chala ki pyaaz taiyaar tha?". Use a small gender map (gajar f, pyaaz m, chicken m, dal f, sabzi f) and a sensible default. Capitalize the first letter.

Tests must include the three freeze controls: (a) pyaaz bhuno then "Ab tamatar daalo" opens a question; (b) a stated cue ("Tamatar tab daalo jab pyaaz golden ho jaaye", so `cue_text` set) opens none; (c) ghee daala (kind add) then "Ab gajar daal ke bhuno" opens none. Build the Proposal and states by hand in the test.

## server/app.py, server/fake_pipeline.py, web/ (Sonnet)

`create_app(pipeline: Pipeline, audio: AudioSink | None = None, fixtures_dir: Path = Path("fixtures"), clips_dir: Path = Path("data/clips")) -> FastAPI`. Bind uvicorn to 127.0.0.1 only. `python -m server.app` starts it with `FakePipeline` until the real pipeline lands.

WebSocket `/ws`. Client to server, JSON text frames:
- `{"type":"start","clips_allowed":bool,"mode":"live"|"replay"|"typed","fixture":"halwa","speed":1.0}`. The server creates a session id and replies with a `state` Delta.
- `{"type":"text","text":"..."}`: a typed line (origin "typed").
- `{"type":"pause"}`, `{"type":"resume"}`, `{"type":"stop"}`.
- `{"type":"confirm","question_id":"q1","accept":true}` (accept false means Skip).
- Binary frames: PCM16 little-endian mono 16 kHz, about 100 ms each, sent only in live mode while not paused. Forward them to `audio.feed`. If `audio` is None, send one `notice` Delta: "Live speech is not connected yet."

Server to client: `Delta` JSON. Replay mode reads `fixtures/<fixture>.json` and feeds each cook line to `pipeline.handle_final` as an `Utterance` with `origin="replay"`, waiting `t_ms` differences divided by `speed`. Assistant lines in a fixture are skipped; the pipeline produces questions itself. A background ticker calls `pipeline.tick` every 500 ms with the time since session start and the end of the last utterance.

REST: `GET /api/sessions` → `list[SessionSummary]`. `GET /api/sessions/{id}` → `{"state": SessionState, "history": [Revision]}`. `GET /api/clips/{utterance_id}` → `audio/wav` from `clips_dir`, 404 if missing. Static files from `web/` at `/`.

`FakePipeline` is in-memory and only for UI work. It turns each utterance into a plain step (ingredient None, action = the text) and opens no questions. Label its output in the trace as `{"decided_by": "fake"}`.

`web/` is plain HTML, CSS and ES modules, with no build step:
- `index.html`, `app.js`, `style.css`, `pcm-worklet.js` (AudioWorklet that downsamples the mic to 16 kHz PCM16 and posts about 100 ms chunks).
- Screens: consent (clips yes or text only; mode live, replay sample or type lines), recording (state in words, elapsed time, Pause, Stop, partial caption line, live recipe card, one question card with Confirm and Skip, a collapsible "How Miraaz decided" trace list), recipes list, recipe view (steps, "Not specified" for unknown amounts, corrected values marked with a history toggle showing old → new and the source utterance, a play button for the cue clip).
- Replay mode shows a visible label: "Sample lines replayed, processed by Miraaz now".
- Accessibility: 44 px targets, visible focus, labels on controls, state in text and not only colour.

## server/rules.py and server/reducer.py (orchestrator)

```python
# rules.py
def statements(state: SessionState, utterance: Utterance) -> list[Utterance]  # split "Pyaaz bhuno. Ab tamatar daalo."
def join(fragment: Utterance, nxt: Utterance) -> Utterance                    # held "Nahi, do nahi" + "dhai chamach."
def propose(state: SessionState, utterance: Utterance) -> Proposal | None     # None = rules cannot decide
# reducer.py (pure)
def apply(state: SessionState, utterance: Utterance, proposal: Proposal) -> ApplyResult | Rejection
# adapter.py
def from_model(raw: str, state: SessionState, utterance: Utterance) -> Proposal | Rejection
```

`statements` splits only on sentence ends (". ", "?", "!", "।"), never on commas or semicolons, and keeps a whole utterance together when it answers a pending cue question. Split parts get ids `<id>.1`, `<id>.2`. `propose` returns `no_change` with note "fragment" for an unfinished repair such as "Nahi, do nahi". The caller holds it and calls `join` with the next statement. The joined proposal lists the fragment id in `evidence_ids`.

Clarify texts are fixed by the owner pack: two candidates → "Shuru wala ghee ya baad wala?" (ingredient name substituted); dahi or dhai → "Dhai chamach ghee, ya dahi?".

Reducer behaviour that other modules can rely on:
- `no_change` returns the same state and no revisions.
- `add` appends a step `s{n}` with `ord = n`, plus a revision with field "step". An add with `dish` set and no ingredient sets the dish instead, with field "dish". An add with phase "completed" whose ingredient matches exactly one existing "planned" step completes that step instead (revision field "phase"), so "daalenge" then "daal diya" gives one step.
- `correct` changes only the named fields of the target step and writes one revision per changed field with the old and new values.
- `answer` sets the target step's `cue_text` and `cue_utterance_id` and marks the question answered. With note "skip" it marks the question skipped and leaves the cue unknown.
- `clarify` opens a question of kind "clarify" and changes no step.
- Each applied change increments `state.revision` by one per proposal.
- A proposal is rejected if its base_revision is stale, its evidence span is not in the utterance, its target or question does not exist, or the utterance source is "assistant".

## Fixture expect keys

Used by tests for `fixtures/halwa.json` (lines processed in order) and `fixtures/edge.json` (single cases).

| Key | Meaning |
|---|---|
| `op` | The proposal op returned by rules for this case |
| `dish` | `state.dish` equals this string |
| `steps` | Number of steps equals the list length; each item is a partial match on the keys present (`ingredient`, `kind`, `action`, `qty`, `qty_max`, `amount_text`, `unit`, `phase`, `cue_text`); `null` means the field must be None |
| `cue_contains` | Inside a step item: `cue_text` contains this text, case-insensitive |
| `cue_utterance` | Inside a step item: `cue_utterance_id` equals this id |
| `corrections` | Map of step id to the number of revisions with op "correct" for it; `{}` means none at all |
| `open_questions` | Number of questions with status "open" or "asked" |
| `question` | Partial match on the single open or asked question |
| `clarify_contains` | The open clarify question's text contains this text, case-insensitive |
| `steps_unchanged` | Steps equal the steps before this line |
| `unchanged` | The whole state equals the state before this line |

In `halwa.json`, a line with `source: "assistant"` is not sent to rules. The test calls `cuepolicy.due(state, now_ms=t_ms, last_speech_end_ms=t_ms - 10000)` and saves the returned question as asked.
