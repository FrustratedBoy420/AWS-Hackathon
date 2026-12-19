// Miraaz browser UI. Plain ES module. All text is set with textContent (no innerHTML).
const $ = (id) => document.getElementById(id);
const SCREENS = ["consent", "record", "list", "view"];

const S = {
  ws: null, mode: "typed", paused: false, stopped: false, startedAt: 0, timer: null,
  state: null, revisions: [], traces: [], question: null,
  audioCtx: null, stream: null,
};

function show(name) {
  for (const s of SCREENS) $("screen-" + s).hidden = s !== name;
  $("main").focus();
}
function setText(id, text) { const el = $(id); el.textContent = text || ""; el.hidden = !text; }
function el(tag, text, cls) {
  const e = document.createElement(tag);
  if (text != null) e.textContent = text;
  if (cls) e.className = cls;
  return e;
}

// ---------- formatting ----------
const PHASE_WORDS = { instruction: "Instruction", planned: "Planned", completed: "Done" };
function fmtQty(q) {
  if (q == null) return null;
  const whole = Math.floor(q), frac = q - whole;
  const f = { 0.25: "¼", 0.5: "½", 0.75: "¾" }[frac];
  if (frac === 0) return String(q);
  if (f) return (whole ? String(whole) : "") + f;
  return String(q);
}
function stepLine(st) {
  const qty = fmtQty(st.qty);
  let q;
  if (qty == null) q = st.amount_text ? st.amount_text : "Not specified";
  else {
    q = [qty, st.qty_max != null ? "to " + fmtQty(st.qty_max) : "", st.unit || ""].filter(Boolean).join(" ");
    if (st.amount_text) q += " (" + st.amount_text + ")";
  }
  return { q, name: [st.ingredient, st.action].filter(Boolean).join(" ") };
}

// ---------- recipe card ----------
function renderRecipe(box, state, revisions) {
  box.replaceChildren();
  box.appendChild(el("h3", state.dish || "Recipe (dish abhi pata nahi)"));
  if (!state.steps.length) { box.appendChild(el("p", "Abhi koi step nahi. / No steps yet.", "muted")); return; }
  const ol = el("ol", null, "steps");
  for (const st of state.steps) {
    const li = el("li");
    const { q, name } = stepLine(st);
    if (st.cue_text) {
      const c = el("p", null, "cue");
      c.appendChild(el("span", "Cue: " + st.cue_text + " "));
      if (state.clips_allowed && st.cue_utterance_id) addClipButton(c, st.cue_utterance_id);
      li.appendChild(c);
    }
    li.appendChild(el("span", name + ": "));
    li.appendChild(el("strong", q));
    li.appendChild(el("span", PHASE_WORDS[st.phase] || "Done", "tag"));
    const fixes = revisions.filter((r) => r.step_id === st.id && r.op === "correct");
    if (fixes.length) {
      li.appendChild(el("span", "Corrected / Sudhara", "tag"));
      const d = el("details");
      d.appendChild(el("summary", "History (" + fixes.length + ")"));
      const ul = el("ul", null, "hist");
      for (const r of fixes) {
        ul.appendChild(el("li", `${r.field}: ${r.old_value ?? "Not specified"} → ${r.new_value ?? "Not specified"} (utterance ${r.utterance_id})`));
      }
      d.appendChild(ul);
      li.appendChild(d);
    }
    ol.appendChild(li);
  }
  box.appendChild(ol);
}

async function addClipButton(parent, utteranceId) {
  try {
    const res = await fetch("/api/clips/" + encodeURIComponent(utteranceId));
    if (!res.ok) return; // clip missing: leave the button hidden
    const url = URL.createObjectURL(await res.blob());
    const b = el("button", "Play cook's voice / Awaaz sunein");
    b.type = "button";
    b.addEventListener("click", () => { new Audio(url).play().catch(() => { b.textContent = "Cannot play"; }); });
    parent.appendChild(b);
  } catch { /* offline: no button */ }
}

// ---------- recording ----------
function listenWords() {
  if (S.stopped) return "Stopped";
  if (S.stopping) return "Finishing recipe…";
  if (!S.state) return "Connecting…";
  if (S.paused) return "Paused, not listening / Ruka hua";
  if (S.mode === "live" && !S.audioCtx) return "Waiting for microphone…";
  if (S.mode === "live") return "Listening / Sun raha hai";
  if (S.mode === "replay") return "Replaying sample lines";
  return "Ready for typed lines";
}
function refreshStatus() {
  $("listen-state").textContent = listenWords();
  $("btn-pause").textContent = S.paused ? "Resume / Phir shuru" : "Pause / Ruko";
  const busy = !S.state || S.stopped || S.stopping;
  $("btn-pause").disabled = busy || (S.mode === "live" && !S.audioCtx);
  $("btn-stop").disabled = S.stopped || S.stopping;
  for (const id of ["nav-new", "nav-list"]) $(id).disabled = !S.stopped;
  for (const id of ["q-confirm", "q-skip"]) $(id).disabled = busy || S.paused;
  for (const control of $("typed-form").elements) control.disabled = busy || S.paused;
}
function tickClock() {
  const s = Math.floor((Date.now() - S.startedAt) / 1000);
  $("elapsed").textContent = `${Math.floor(s / 60)}:${String(s % 60).padStart(2, "0")}`;
}

function send(obj) { if (S.ws && S.ws.readyState === WebSocket.OPEN) S.ws.send(JSON.stringify(obj)); }

function renderTrace() {
  const ol = $("trace-list");
  ol.replaceChildren();
  for (const t of S.traces) ol.appendChild(el("li", JSON.stringify(t)));
}
function renderQuestion() {
  const q = S.question;
  $("question").hidden = !q;
  $("q-confirm").hidden = q?.kind !== "clarify";
  if (q) $("question-text").textContent = q.text;
}

function onDelta(d) {
  if (d.type === "state" && d.state) {
    S.state = d.state;
    refreshStatus();
    S.revisions.push(...(d.revisions || []));
    if (d.trace) { S.traces.push(d.trace); renderTrace(); }
    renderRecipe($("live-card"), S.state, S.revisions);
    const open = d.state.questions.find((q) => q.status === "asked");
    S.question = open || null;
    renderQuestion();
    if (d.state.stopped) { S.stopped = true; refreshStatus(); stopMic(); finishUi(); }
  } else if (d.type === "question" && d.question) {
    S.question = d.question.status === "asked" ? d.question : null; renderQuestion();
  } else if (d.type === "partial") {
    $("caption").textContent = d.text || "";
  } else if (d.type === "utterance") {
    $("caption").textContent = d.utterance?.text || "";
  } else if (d.type === "notice") {
    setText("notice", d.text);
  } else if (d.type === "rejected" || d.type === "pending") {
    if (d.trace) { S.traces.push(d.trace); renderTrace(); }
    setText("notice", d.reason ? "Not applied: " + d.reason : d.text);
  } else if (d.type === "error") {
    setText("notice", "Error: " + (d.reason || "unknown"));
  }
}

function finishUi() {
  clearInterval(S.timer);
  S.ws?.close();
  for (const id of ["btn-pause", "q-confirm", "q-skip"]) $(id).disabled = true;
  $("typed-form").hidden = true;
}

async function startSession() {
  const mode = document.querySelector('input[name="mode"]:checked').value;
  const clips = document.querySelector('input[name="clips"]:checked').value === "yes";
  setText("consent-error", "");
  if (mode === "live" && !(navigator.mediaDevices && navigator.mediaDevices.getUserMedia)) {
    setText("consent-error", "Is browser mein mic nahi chal sakta. Replay ya typed mode chunein. / Microphone not available here.");
    return;
  }
  Object.assign(S, { mode, stopping: false, paused: false, stopped: false, state: null, revisions: [], traces: [], question: null });
  for (const id of ["btn-pause", "q-confirm", "q-skip"]) $(id).disabled = false;
  $("live-card").replaceChildren(); renderTrace(); renderQuestion();
  setText("notice", ""); setText("mic-error", ""); $("caption").textContent = "";
  $("replay-label").hidden = mode !== "replay";
  $("typed-form").hidden = mode !== "typed";
  show("record");
  S.startedAt = Date.now(); tickClock(); S.timer = setInterval(tickClock, 1000);
  refreshStatus();

  const proto = location.protocol === "https:" ? "wss" : "ws";
  const ws = new WebSocket(`${proto}://${location.host}/ws`);
  S.ws = ws;
  ws.binaryType = "arraybuffer";
  ws.addEventListener("open", async () => {
    send({ type: "start", clips_allowed: clips, mode, fixture: "halwa", speed: 1.0 });
    if (mode === "live") await startMic(ws);
  });
  ws.addEventListener("message", (ev) => { if (S.ws !== ws) return; try { onDelta(JSON.parse(ev.data)); } catch { setText("notice", "Bad message from server."); } });
  ws.addEventListener("close", () => { if (S.ws === ws && !S.stopped) { S.stopped = true; setText("notice", "Connection closed. / Connection band ho gaya."); stopMic(); finishUi(); refreshStatus(); } });
}

function stopSession() {
  if (S.stopped || S.stopping || !S.ws) return;
  S.stopping = true;
  stopMic();
  refreshStatus();
  if (S.ws.readyState === WebSocket.OPEN) send({ type: "stop" });
  else S.ws.close();
}
window.addEventListener("pagehide", stopSession);

async function startMic(ws) {
  const current = () => S.ws === ws && !S.stopped && !S.stopping;

  try {
    const stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true, noiseSuppression: true } });
    if (!current()) {
      stream.getTracks().forEach(track => track.stop());
      return;
    }
    S.stream = stream;
  } catch (e) {
    if (!current()) return;
    const denied = e && (e.name === "NotAllowedError" || e.name === "SecurityError");
    setText("mic-error", denied
      ? "Mic ki permission nahi mili. Browser mein mic allow karein, ya Type mode chunein. / Microphone permission was denied."
      : "Mic nahi mila. / No microphone found.");
    stopSession();
    return;
  }
  try {
    const ctx = new AudioContext();
    S.audioCtx = ctx;
    await ctx.audioWorklet.addModule("pcm-worklet.js");
    if (!current()) return;
    const src = ctx.createMediaStreamSource(S.stream);
    const node = new AudioWorkletNode(ctx, "pcm-worklet");
    node.port.onmessage = (ev) => {
      if (current() && !S.paused && ws.readyState === WebSocket.OPEN) ws.send(ev.data);
    };
    src.connect(node);
    refreshStatus();
  } catch {
    if (!current()) return;
    setText("mic-error", "Mic audio shuru nahi hua. / Could not start audio capture.");
    stopSession();
  }
}
function stopMic() {
  if (S.stream) S.stream.getTracks().forEach((t) => t.stop());
  if (S.audioCtx) S.audioCtx.close().catch(() => {});
  S.stream = null; S.audioCtx = null;
}

// ---------- recipes ----------
async function openList() {
  show("list");
  const ul = $("recipes");
  ul.replaceChildren();
  try {
    const res = await fetch("/api/sessions");
    const rows = await res.json();
    $("list-empty").hidden = rows.length > 0;
    for (const r of rows) {
      const li = el("li");
      const b = el("button", `${r.dish || "Recipe"} · ${r.steps} steps · ${r.stopped_at ? "done" : "in progress"} · ${r.started_at}`);
      b.type = "button";
      b.addEventListener("click", () => openRecipe(r.session_id));
      li.appendChild(b); ul.appendChild(li);
    }
  } catch { $("list-empty").hidden = false; $("list-empty").textContent = "Recipes load nahi hui. / Could not load recipes."; }
}
async function openRecipe(id) {
  show("view"); setText("view-error", ""); $("view-card").replaceChildren();
  try {
    const res = await fetch("/api/sessions/" + encodeURIComponent(id));
    if (!res.ok) throw new Error("not found");
    const data = await res.json();
    renderRecipe($("view-card"), data.state, data.history);
  } catch { setText("view-error", "Recipe nahi mili. / Recipe not found."); }
}

// ---------- wiring ----------
$("btn-start").addEventListener("click", startSession);
$("nav-new").addEventListener("click", () => show("consent"));
$("nav-list").addEventListener("click", openList);
$("view-back").addEventListener("click", openList);
$("btn-pause").addEventListener("click", () => {
  S.paused = !S.paused;
  S.stream?.getTracks().forEach(track => { track.enabled = !S.paused; });
  send({ type: S.paused ? "pause" : "resume" }); refreshStatus();
});
$("btn-stop").addEventListener("click", stopSession);
$("typed-form").addEventListener("submit", (ev) => {
  ev.preventDefault();
  const inp = $("typed-text"), text = inp.value.trim();
  if (text && !S.paused && !S.stopping && S.state) { send({ type: "text", text }); inp.value = ""; }
  inp.focus();
});
for (const [id, accept] of [["q-confirm", true], ["q-skip", false]]) {
  $(id).addEventListener("click", () => {
    if (S.question) { send({ type: "confirm", question_id: S.question.id, accept }); S.question = null; renderQuestion(); }
  });
}
show("consent");
