import { dish, lang, question, reasonKey, t } from "./locale.js";

// UI rendering is text-only, including transcripts and untrusted model output.
export function el(tag, text, cls) {
  const node = document.createElement(tag);
  if (text != null) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}
export function button(label, click, cls) {
  const b = el("button", label, cls);
  b.type = "button";
  b.onclick = click;
  return b;
}
export function clock(ms) {
  const seconds = Math.floor(ms / 1000);
  return Math.floor(seconds / 60) + ":" + String(seconds % 60).padStart(2, "0");
}
export function status(row) {
  if (row.status === "incomplete" && row.saved_at) return t("savedPartial");
  return t(row.status || "Mock");
}

let audio;
export function silence() {
  if (audio) audio.pause();
  audio = null;
}
function voice(sid, item) {
  const player = new Audio();
  player.preload = "none";
  player.src = "/api/sessions/" + encodeURIComponent(sid) + "/clips/" + encodeURIComponent(item.id);
  const b = button(t("play"), async () => {
    if (!player.paused) return silence();
    silence();
    audio = player;
    player.currentTime = 0;
    try { await player.play(); }
    catch { b.textContent = t("noClip"); }
  });
  player.onplaying = () => { b.textContent = t("playingClip"); };
  player.onpause = () => { b.textContent = t("play"); };
  return b;
}

function ingredient(key) {
  return t(key === "palak" ? "spinach" : key);
}
function words(st, data) {
  if (data?.mode === "written") return st.action;
  const pair = [t(st.action), ingredient(st.ingredient)].filter(Boolean);
  return (lang === "en" ? pair : pair.reverse()).join(" ");
}
function quote(text) {
  const p = el("p", "“" + text + "”");
  p.dir = "auto";
  return p;
}
function cueBox(step, data, lookup) {
  const cue = el("div", null, "cue");
  cue.append(el("b", t("cue")), quote(step.cue_text));
  if (data && data.mode !== "written") {
    const u = lookup(step.cue_utterance_id);
    if (u?.clip) cue.append(voice(data.state.session_id, u));
    else cue.append(el("small", data.state.clips_allowed ? t("noClip") : t("text")));
  }
  return cue;
}

export function renderGuide(box, data, index) {
  const step = data.state.steps[index];
  const lookup = id => data.evidence.find(u => u.id === id?.split(".")[0]);
  box.replaceChildren(el("p", t("step") + " " + step.ord + " / " + data.state.steps.length, "overline"));
  if (step.cue_text) box.append(cueBox(step, data, lookup));
  box.append(el("h3", words(step, data)), el("p", (step.ingredient ? amount(step) + " · " : "") + t(step.phase)));
  for (const id of step.evidence_ids) {
    const item = lookup(id);
    if (item?.clip && id !== step.cue_utterance_id) box.append(source(item, data));
  }
}
function qty(n) {
  if (n == null) return t("unknown");
  if (typeof n !== "number") return String(n);
  const whole = Math.floor(n);
  const fraction = { .25: "¼", .5: "½", .75: "¾" }[n - whole];
  return fraction ? (whole || "") + fraction : String(n);
}
function amount(step) {
  const value = step.qty == null ? step.amount_text || t("unknown") :
    qty(step.qty) + (step.qty_max == null ? "" : "–" + qty(step.qty_max));
  // Preserve the order of Western digits, ranges and vulgar fractions in RTL text.
  const quantity = lang === "ur" && step.qty != null ? "\u2066" + value + "\u2069" : value;
  return quantity + (step.unit ? " " + t(step.unit) : "");
}
export function forWriting(step, data) {
  return {
    ingredient: data.mode === "written" ? step.ingredient : ingredient(step.ingredient),
    amount: step.qty == null && !step.amount_text ? "" : amount(step).replace(/[\u2066\u2069]/g, ""),
    method: words(step, data), cue: step.cue_text, phase: step.phase
  };
}
function source(item, data) {
  const block = el("blockquote", null, "source");
  const sid = data.state.session_id;
  if (data.mode === "written") {
    block.append(el("small", t("written")), quote(item.text));
    return block;
  }
  const allow = data.state.clips_allowed;
  const kind = data.mode === "import" ? "imported" : data.mode === "wav" ? "wav" : item.origin;
  const stamp = "\u2066" + clock(item.start_ms) + " – " + clock(item.end_ms) + "\u2069";
  block.append(el("span", data.mode === "edited" ? t("edited") : stamp + " · " + t(kind)),
    quote(item.text));
  if (item.clip) block.append(voice(sid, item));
  else if (allow && item.origin !== "typed") block.append(t("noClip"));
  return block;
}
function heldReason(attempt) {
  if (attempt?.rules?.note === "fragment" && !attempt.validation) return t("heldFragment");
  const reason = attempt?.validation?.reason || attempt?.validation;
  if (reason === "evidence_not_in_utterance") {
    const detail = attempt.validation.detail;
    if (detail === "amount_text" || detail === "article and unit") return t("heldAmount");
    if (detail === "cue_text") return t("heldCue");
  }
  const field = reason === "guard_disagreement" ? attempt.conflict_field : reason;
  if (["qty", "qty_max", "unit", "amount_text", "negative_quantity"].includes(field)) return t("heldAmount");
  if (["target_step_id", "question_id", "unknown_target", "unknown_question"].includes(field)) return t("heldTarget");
  if (field === "ingredient") return t("heldIngredient");
  if (field === "phase") return t("heldPhase");
  if (field === "cue_text") return t("heldCue");
  if (["action", "step_kind", "missing_guard"].includes(field)) return t("heldUnknown");
  if (field === "op") return t("heldOperation");
  return t(reason ? "heldOutput" : "heldUnknown");
}
export function renderRecipe(box, state, revisions, data = null, correctCopy = null) {
  const evidence = new Map((data?.evidence || []).map(u => [u.id, u]));
  const lookup = id => evidence.get(id?.split(".")[0]) || evidence.get(id);
  const heldOpen = box.querySelector("details.held")?.open;
  const expanded = new Set([...box.querySelectorAll("details[open]")].map(d => d.dataset.step));
  box.replaceChildren();
  const method = el("div", null, "method");
  if (data) {
    const spread = el("div", null, "spread");
    const side = el("div", null, "ledger");
    const ingredients = el("ul", null, "ingredients");
    for (const step of state.steps.filter(st => st.ingredient)) {
      const li = el("li");
      const name = el("span", data.mode === "written" ? step.ingredient : ingredient(step.ingredient));
      name.append(el("small", t("step") + " " + step.ord));
      li.append(name, el("strong", amount(step)));
      ingredients.append(li);
    }
    if (ingredients.children.length) {
      side.append(el("h3", t("ingredients")), ingredients);
      spread.append(side);
    } else spread.classList.add("single");
    method.append(el("h3", t("method")));
    spread.append(method);
    box.append(spread);
  } else {
    box.append(el("h3", state.dish ? dish(state.dish) : t("recipe"), "ruled"), method);
  }
  if (!state.steps.length) method.append(el("p", t(correctCopy ? "noMethod" : "noSteps"), "muted"));
  const list = el("ol", null, "steps");
  for (const st of state.steps) {
    const li = el("li");
    if (st.cue_text) li.append(cueBox(st, data, lookup));
    li.append(el("strong", words(st, data)), document.createTextNode(st.ingredient ? " · " + amount(st) : ""),
      el("span", t(st.phase), "tag"));
    const changes = revisions.filter(r => r.step_id === st.id && r.op === "correct");
    if (changes.length) li.append(el("span", t("corrected"), "tag"));
    if (changes.length || data) {
      const details = el("details");
      details.dataset.step = st.id;
      details.open = expanded.has(st.id);
      details.append(el("summary", changes.length ? t("history") : t("sources")));
      for (const r of changes) {
        const delta = el("bdi", qty(r.old_value) + " → " + qty(r.new_value));
        delta.dir = "ltr";
        const change = el("p", t(r.field) + " · ");
        change.append(delta, " · " + t("revision") + " " + r.rev + " · " + t(r.decided_by));
        details.append(change);
        if (!data) details.append(el("small", t("source") + " " + r.utterance_id.split("-").at(-1)));
      }
      for (const id of st.evidence_ids) {
        const item = lookup(id);
        if (item) {
          const r = revisions.find(rev => rev.step_id === st.id && rev.utterance_id === id);
          if (r && data.mode !== "written") details.append(el("b", t("revision") + " " + r.rev + " · " + t(r.decided_by)));
          details.append(source(item, data));
        }
      }
      li.append(details);
    }
    list.append(li);
  }
  method.append(list);
  if (!data) return;
  const gaps = el("ul", null, "hist");
  for (const item of data.gaps || []) {
    const interval = item.start_sample == null ? "" : " · " + clock(item.start_sample / 16) +
      (item.end_sample == null ? " " + t("onward") : " – " + clock(item.end_sample / 16));
    gaps.append(el("li", t(reasonKey(item.reason)) + interval));
  }
  for (const q of state.questions.filter(q => q.status !== "answered")) {
    const pending = q.status === "expired" && q.pending_proposal_json;
    const entry = el("li", pending ? t("confirm") : question(q, state) + " · " + t(q.status));
    if (pending) {
      const item = lookup(JSON.parse(q.pending_proposal_json).utterance_id);
      if (item) entry.append(source(item, data));
    }
    gaps.append(entry);
  }
  if (state.pending_utterance_ids.length) {
    const attempts = new Map((data.attempts || []).map(a => [a.utterance_id, a]));
    const held = el("details", null, "held");
    held.dataset.step = "held";
    held.open = heldOpen ?? (!correctCopy || !state.steps.length);
    const entries = el("ol");
    held.append(el("summary", t("heldPhrases") + " · " + state.pending_utterance_ids.length),
      el("p", t("heldHelp")), entries);
    for (const id of state.pending_utterance_ids) {
      const item = lookup(id);
      const li = el("li");
      li.append(el("strong", heldReason(attempts.get(id))));
      if (item) {
        // A split phrase has its own words, but only the original line owns a clip.
        const text = evidence.get(id)?.text || item.text;
        li.append(source({...item, text}, data));
        if (correctCopy) {
          const fix = button(t("fixPhrase"), () => correctCopy(item.id, text));
          fix.setAttribute("aria-haspopup", "dialog");
          fix.setAttribute("aria-label", t("fixPhrase") + " · " + text);
          li.append(fix);
        }
      }
      entries.append(li);
    }
    if (correctCopy) box.prepend(held);
    else box.append(held);
  }
  if (gaps.children.length) box.append(el("h3", t("open")), gaps);
  if (data.mode && data.mode !== "written" && data.evidence?.length) {
    const transcript = el("details", null, "transcript");
    transcript.dataset.step = "transcript";
    transcript.open = !state.steps.length || expanded.has("transcript");
    transcript.append(el("summary", t("transcript")));
    if (["import", "live", "wav"].includes(data.mode)) transcript.append(el("p", t("verifyText"), "muted"));
    for (const item of data.evidence) {
      if (!item.id.includes(".")) transcript.append(source(item, data));
    }
    box.append(transcript);
  }
}

export function renderTrace(ol, traces) {
  ol.replaceChildren();
  for (const t of traces) {
    const item = el("li");
    item.dir = "ltr";
    item.lang = "en";
    const verdict = t.validation?.reason || t.validation || t.disposition || "pending";
    item.append(el("strong", t.mode || "Held fragment"),
      el("p", "Reducer · " + verdict + (t.decided_by ? " · " + t.decided_by : "") +
        (t.revision != null ? " · revision " + t.revision : "")));
    const times = Object.entries({ Finalize: t.finalize_ms, Queue: t.queue_ms, Speech: t.asr_ms,
      Agent: t.agent_ms, Commit: t.apply_ms, "Speech end to commit": t.speech_to_commit_ms,
      "Last voiced frame to paint (estimate)": t.visible_ms })
      .filter(([, ms]) => ms != null).map(([label, ms]) => label + " " + ms + " ms");
    if (times.length) item.append(el("p", times.join(" · "), "muted"));
    if (t.rules) item.append(el("p", "Rules · " + JSON.stringify(t.rules)));
    if (t.agent_raw != null) {
      if (t.input) item.append(el("b", "Agent input"), el("pre", t.input));
      if (t.sdk_attempts) item.append(el("p", "SDK calls · " + t.sdk_attempts));
      item.append(el("p", "Allowed targets · " + [...(t.allowed_entries || []),
        ...(t.allowed_questions || [])].join(", ")), el("b", "Strands proposal"),
        el("pre", t.agent_raw || "No response"));
    }
    ol.appendChild(item);
  }
}
