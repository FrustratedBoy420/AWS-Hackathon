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
export const modes = { live: "Live microphone", typed: "Typed", replay: "Sample text replay",
  wav: "Prerecorded audio replay" };
export function status(row) {
  if (row.status === "incomplete") return row.saved_at ? "Saved incomplete" : "Incomplete";
  return { saved: "Saved", review: "Ready for review", recording: "In progress" }[row.status] || "Mock";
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
  const b = button("▶ Play voice", async () => {
    if (!player.paused) return silence();
    silence();
    audio = player;
    player.currentTime = 0;
    try { await player.play(); }
    catch { b.textContent = "Clip unavailable"; }
  });
  player.onplaying = () => { b.textContent = "Stop playback"; };
  player.onpause = () => { b.textContent = "▶ Play voice"; };
  return b;
}

const phase = { instruction: "Instruction", completed: "Done", planned: "Planned" };
const actions = { daalna: "Add", bhunna: "Roast", grate: "Grate", kaatna: "Cut", pakana: "Cook" };
function qty(n) {
  if (n == null) return "Not specified";
  if (typeof n !== "number") return String(n);
  const whole = Math.floor(n);
  const fraction = { .25: "¼", .5: "½", .75: "¾" }[n - whole];
  return fraction ? (whole || "") + fraction : String(n);
}
function amount(step) {
  const value = step.qty == null ? step.amount_text || "Not specified" :
    qty(step.qty) + (step.qty_max == null ? "" : "–" + qty(step.qty_max));
  return value + (step.unit ? " " + step.unit : "");
}
function source(item, sid, allow) {
  const block = el("blockquote", null, "source");
  block.append(el("span", clock(item.start_ms) + " – " + clock(item.end_ms) + " · " + item.origin),
    el("p", "“" + item.text + "”"));
  if (item.clip) block.append(voice(sid, item));
  else if (allow && item.origin !== "typed") block.append("Clip unavailable");
  return block;
}
export function renderRecipe(box, state, revisions, data = null) {
  const sid = state.session_id;
  const evidence = new Map((data?.evidence || []).map(u => [u.id, u]));
  const lookup = id => evidence.get(id?.split(".")[0]) || evidence.get(id);
  const expanded = new Set([...box.querySelectorAll("details[open]")].map(d => d.dataset.step));
  box.replaceChildren(el("h3", state.dish || "Your recipe"));
  if (data) {
    const ingredients = el("ul", null, "ingredients");
    for (const step of state.steps.filter(st => st.ingredient)) {
      const li = el("li");
      li.append(el("span", step.ingredient + " · step " + step.ord), el("strong", amount(step)));
      ingredients.append(li);
    }
    if (ingredients.children.length) box.append(el("p", "Ingredients by use", "kicker"), ingredients);
    box.append(el("p", "Method", "kicker"));
  }
  if (!state.steps.length) box.append(el("p", "No steps yet. Try “Do chamach ghee daala.”", "muted"));
  const list = el("ol", null, "steps");
  for (const st of state.steps) {
    const li = el("li");
    if (st.cue_text) {
      const cue = el("div", null, "cue");
      cue.append(el("b", "Before this step"), el("p", st.cue_text));
      if (data) {
        const u = lookup(st.cue_utterance_id);
        if (u?.clip) cue.append(voice(sid, u));
        else cue.append(el("small", state.clips_allowed ? "Clip unavailable" : "Text only"));
      }
      li.append(cue);
    }
    const action = actions[st.action] || st.action;
    li.append(el("strong", [action, st.ingredient].filter(Boolean).join(" ")),
      document.createTextNode(" · " + amount(st)), el("span", phase[st.phase], "tag"));
    const changes = revisions.filter(r => r.step_id === st.id && r.op === "correct");
    if (changes.length) li.append(el("span", "Corrected", "tag"));
    if (changes.length || data) {
      const details = el("details");
      details.dataset.step = st.id;
      details.open = expanded.has(st.id);
      details.append(el("summary", changes.length ? "Correction history & sources" : "Sources"));
      for (const r of changes) {
        const label = { qty: "Amount", qty_max: "Range end", amount_text: "Spoken amount" }[r.field];
        details.append(el("p", (label || r.field) + " · " + qty(r.old_value) + " → " +
          qty(r.new_value) + " · revision " + r.rev + " · " + r.decided_by));
        if (!data) details.append(el("small", "Source " + r.utterance_id.split("-").at(-1)));
      }
      for (const id of st.evidence_ids) {
        const item = lookup(id);
        if (item) {
          const r = revisions.find(rev => rev.step_id === st.id && rev.utterance_id === id);
          if (r) details.append(el("b", "Revision " + r.rev + " · " + r.decided_by));
          details.append(source(item, sid, state.clips_allowed));
        }
      }
      li.append(details);
    }
    list.append(li);
  }
  box.append(list);
  if (!data) return;
  const gaps = el("ul", null, "hist");
  for (const item of data.gaps || []) {
    const interval = item.start_sample == null ? "" : " · " + clock(item.start_sample / 16) +
      (item.end_sample == null ? " onward" : " – " + clock(item.end_sample / 16));
    gaps.append(el("li", item.reason.replaceAll("_", " ") + interval));
  }
  for (const q of state.questions.filter(q => q.status !== "answered")) {
    const pending = q.status === "expired" && q.pending_proposal_json;
    const entry = el("li", pending ? "Needs confirmation" : q.text + " · " + q.status);
    if (pending) {
      const item = lookup(JSON.parse(q.pending_proposal_json).utterance_id);
      if (item) entry.append(source(item, sid, state.clips_allowed));
    }
    gaps.append(entry);
  }
  for (const id of state.pending_utterance_ids) {
    const item = lookup(id);
    const li = el("li", "Needs review · no change applied");
    if (item) li.append(source(item, sid, state.clips_allowed));
    gaps.append(li);
  }
  if (gaps.children.length) box.append(el("h3", "Open details"), gaps);
}

export function renderTrace(ol, traces) {
  ol.replaceChildren();
  for (const t of traces) {
    const item = el("li");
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
