import { el, button, clock, modes, renderRecipe, renderTrace, silence, status } from "./recipe.js";

const $ = id => document.getElementById(id);
const S = { stopped: true, ws: null, stream: null, audioCtx: null, page: "", version: 0 };
let currentRecipe;
let deleting;
const date = value => new Date(value).toLocaleString(undefined, { dateStyle: "medium", timeStyle: "short" });

function setText(id, text) {
  $(id).textContent = text || "";
  $(id).hidden = !text;
}
function show(page) {
  S.page = page;
  S.version++;
  silence();
  for (const section of document.querySelectorAll("main > section")) {
    section.hidden = section.id !== "screen-" + page;
  }
  $("main").focus();
  window.scrollTo(0, 0);
}
async function api(path, options) {
  const res = await fetch("/api/" + path, options);
  if (!res.ok) throw Error((await res.json().catch(() => ({}))).detail || "Could not load recipe");
  return res.status === 204 ? null : res.json();
}
function modeChanged() {
  const mode = document.querySelector('[name=mode]:checked').value;
  $("wav-choice").hidden = mode !== "wav";
  $("clip-choice").hidden = !["live", "wav"].includes(mode);
  $("btn-start").textContent = mode === "live" ? "Allow microphone & start" : "Start / Shuru";
}
function newRecipe() {
  if (!S.stopped) return;
  document.querySelector('[name=clips][value=no]').checked = true;
  $("wav-file").value = "";
  setText("consent-error", "");
  modeChanged();
  show("consent");
}
async function health() {
  try {
    const info = await api("health");
    $("runtime").textContent = info.backend + (info.agent_ready === false ? " unavailable" : "") +
      " · " + (info.speech || "Text only");
    if (info.speech && document.querySelector("[value=live]").disabled) {
      $("speech-help").hidden = true;
      for (const mode of ["live", "wav"]) document.querySelector('[value="' + mode + '"]').disabled = false;
      if (S.page !== "record") document.querySelector("[value=live]").checked = true;
      modeChanged();
    }
    const busy = info.backlog || info.buffered_frames > 32;
    setText("backlog", !S.stopped && busy ?
      (S.stopping ? "Finishing" : S.paused ? "Paused" : "Still listening") +
      " · processing " + info.backlog + " phrase(s), " + info.buffered_frames + " frames queued" : "");
  } catch { $("runtime").textContent = "Server unavailable · reload to reconnect"; }
}
async function openList() {
  show("list");
  const version = S.version;
  $("recipes").replaceChildren();
  setText("list-empty", "Loading recipes…");
  try {
    const rows = await api("sessions");
    if (S.version !== version) return;
    setText("list-empty", rows.length ? "" : "Your first recipe will appear here. Try a sample without using the microphone.");
    for (const row of rows) {
      const li = el("li");
      const b = button(row.dish || "Untitled recipe", () => openRecipe(row.session_id));
      b.append(el("small", [date(row.started_at), modes[row.mode], status(row), row.steps + " steps"].filter(Boolean).join(" · ")));
      li.append(b);
      if (row.status !== "recording") li.append(button("Delete", () => askDelete(row.session_id, row.dish), "danger"));
      $("recipes").append(li);
    }
  } catch { setText("list-empty", "Could not load recipes. Check the local server and reload."); }
}
async function openRecipe(id) {
  show("view");
  const version = S.version;
  currentRecipe = null;
  $("view-card").replaceChildren();
  $("h-view").textContent = "Opening recipe…";
  $("view-mode").textContent = "";
  $("save").hidden = $("delete").hidden = $("saved-trace").hidden = true;
  setText("view-error", "");
  try {
    const data = await api("sessions/" + id);
    if (version !== S.version) return;
    currentRecipe = data;
    $("h-view").textContent = data.saved_at ? "Saved recipe" : "Review your recipe";
    $("view-mode").textContent = [modes[data.mode] || data.origin, status(data)].filter(Boolean).join(" · ");
    renderRecipe($("view-card"), data.state, data.history, data);
    if (data.state.stopped && !data.saved_at) {
      for (const q of data.state.questions) {
        if (q.status !== "expired" || !q.pending_proposal_json) continue;
        const actions = el("div", null, "row");
        addChoices(actions, q, data.state, async command => {
          try {
            await api("sessions/" + id + "/resolve", {method: "POST",
              headers: {"Content-Type": "application/json"}, body: JSON.stringify(command)});
            if (version === S.version) await openRecipe(id);
          } catch (err) {
            setText("view-error", "Could not apply choice. " + err.message.replaceAll("_", " "));
            for (const b of actions.children) b.disabled = false;
          }
        });
        $("view-card").append(el("p", q.text), actions);
      }
    }
    $("saved-trace").hidden = !data.attempts?.length;
    $("saved-trace").open = false;
    renderTrace($("saved-attempts"), data.attempts || []);
    $("save").hidden = !!data.saved_at || !data.state.stopped || !data.status;
    $("save").textContent = data.status === "incomplete" ? "Save as incomplete" : "Save recipe";
    $("delete").hidden = !data.state.stopped || !data.status;
  } catch { setText("view-error", "Recipe unavailable. Return to Recipes and retry."); }
}
$("save").onclick = async () => {
  const data = currentRecipe;
  $("save").disabled = true;
  try {
    await api("sessions/" + data.state.session_id + "/save", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ revision: data.state.revision, incomplete: data.status === "incomplete" }) });
    if (data === currentRecipe && S.page === "view") await openRecipe(data.state.session_id);
    $("announce").textContent = "Recipe saved locally.";
  } catch (err) { setText("view-error", err.message); }
  finally { $("save").disabled = false; }
};
function askDelete(id, name) {
  silence();
  deleting = id;
  $("delete-name").textContent = name || "Untitled recipe";
  $("confirm-delete").returnValue = "cancel";
  $("confirm-delete").showModal();
}
$("delete").onclick = () => askDelete(currentRecipe.state.session_id, currentRecipe.state.dish);
$("confirm-delete").onclose = async () => {
  if ($("confirm-delete").returnValue !== "delete") return;
  try {
    await api("sessions/" + deleting + "?confirmed=true", { method: "DELETE" });
    currentRecipe = null;
    $("view-card").replaceChildren();
    $("live-card").replaceChildren();
    $("saved-attempts").replaceChildren();
    $("trace-list").replaceChildren();
    $("caption").textContent = "";
    Object.assign(S, { state: null, revisions: [], traces: [], question: null });
    await openList();
    $("announce").textContent = "Recipe deleted.";
  } catch (err) { setText(S.page === "view" ? "view-error" : "list-empty", err.message); }
};

function send(msg) {
  if (S.ws?.readyState === WebSocket.OPEN) S.ws.send(JSON.stringify(msg));
}
function refreshStatus() {
  const busy = !S.state || S.stopped || S.stopping;
  $("listen-state").textContent = S.stopped ? "Stopped" : S.stopping ? "Finishing recipe…" :
    S.paused ? "Paused / Ruka hua" : !S.state ? "Connecting…" :
    ({live: "Listening / Sun raha hai", typed: "Ready for typed lines", replay: "Replaying sample text",
      wav: S.playing ? "Replaying WAV" : "Loading WAV…"})[S.mode];
  $("btn-pause").textContent = S.paused ? "Resume / Phir shuru" : "Pause / Ruko";
  $("btn-pause").disabled = busy || (S.mode === "wav" && !S.playing);
  $("btn-stop").disabled = S.stopped || S.stopping;
  $("nav-new").disabled = $("nav-list").disabled = !S.stopped;
  for (const b of $("choices").children) b.disabled = busy || S.paused;
  for (const b of $("typed-form").elements) b.disabled = busy || S.paused;
}
function renderQuestion() {
  const q = S.state?.questions.find(item => item.status === "asked");
  $("question").hidden = !q;
  const actions = $("choices");
  actions.replaceChildren();
  if (!q) return;
  $("question-text").textContent = q.text;
  $("question-hint").textContent = S.mode === "typed" ? "Type your answer or skip." :
    S.mode === "live" ? "Answer aloud or skip." : "Waiting for the next replayed phrase.";
  addChoices(actions, q, S.state, send);
}
function addChoices(actions, q, state, submit) {
  const choose = (value, label) => actions.append(button(label, () => {
    submit({ type: "choose", question_id: q.id, choice: value, revision: state.revision });
    for (const b of actions.children) b.disabled = true;
  }, value === "skip" ? "" : "primary"));
  if (q.kind === "cue" && q.pending_proposal_json) choose("confirm", "Attach to this step");
  for (const option of q.options) {
    const st = state.steps.find(s => s.id === option);
    choose(option, st ? "Step " + st.ord + " · " + st.ingredient : option);
  }
  choose("skip", "Skip / Chhodo");
}
function onDelta(d) {
  if (d.state && S.state && d.state.revision < S.state.revision) return;
  if (d.trace) {
    S.traces.push(d.trace);
    const last = S.frameTimes.get(d.trace.voice_end_frame);
    const traces = S.traces;
    if (last && d.state) requestAnimationFrame(() => requestAnimationFrame(() => {
      if (traces !== S.traces) return;
      d.trace.visible_ms = Math.round(performance.now() - last);
      renderTrace($("trace-list"), traces);
      api("sessions/" + d.session_id + "/paint", {method: "POST",
        headers: {"Content-Type": "application/json"},
        body: JSON.stringify({ utterance_id: d.trace.utterance_id, ms: d.trace.visible_ms })
      }).catch(() => {});
    }));
    renderTrace($("trace-list"), S.traces);
  }
  if (d.state) {
    S.state = d.state;
    S.revisions.push(...(d.revisions || []));
    renderRecipe($("live-card"), S.state, S.revisions);
    renderQuestion();
    refreshStatus();
    if (d.revisions?.length) {
      const change = d.revisions[0];
      $("announce").textContent = change.op === "correct" ? "Corrected " + change.field + " to " + change.new_value :
        change.op === "answer" ? "Answer recorded" : "Recipe updated";
    }
    if (S.state.stopped) {
      finishUi();
      openRecipe(S.state.session_id);
    }
  }
  if (d.type === "utterance") {
    $("caption").textContent = d.utterance?.text || "";
    setText("notice", "");
  } else if (d.type === "notice") setText("notice", d.text);
  else if (d.type === "pending" || d.type === "rejected") {
    setText("notice", d.reason === "fragment" ? "Waiting for the rest of that phrase…" :
      "Needs review · " + d.reason.replaceAll("_", " "));
  } else if (d.type === "error") {
    setText("notice", d.reason.replaceAll("_", " "));
    if (!S.state) S.ws.close();
  }
}
function finishUi() {
  S.stopped = true;
  clearInterval(S.timer);
  clearInterval(S.poll);
  stopMic();
  S.ws?.close();
  refreshStatus();
}
async function stopSession() {
  if (S.stopped || S.stopping) return;
  S.stopping = true;
  refreshStatus();
  if (S.mode === "live") await flushMic();
  else stopMic();
  if (S.ws?.readyState === WebSocket.OPEN) send({ type: "stop" });
  else S.ws?.close();
}
window.addEventListener("pagehide", stopSession);

async function startSession() {
  const mode = document.querySelector('[name=mode]:checked').value;
  const clips = ["live", "wav"].includes(mode) && document.querySelector("[name=clips]:checked").value === "yes";
  const file = $("wav-file").files[0];
  if (mode === "wav" && !file) return setText("consent-error", "Select a mono WAV recording.");
  setText("consent-error", "");
  const version = S.version;
  $("btn-start").disabled = true;
  try {
    if (mode === "live") {
      const stream = await navigator.mediaDevices.getUserMedia({ audio: { channelCount: 1, echoCancellation: true } });
      if (version !== S.version) { stream.getTracks().forEach(t => t.stop()); return; }
      S.stream = stream;
      S.audioCtx = new AudioContext();
      await S.audioCtx.audioWorklet.addModule("pcm-worklet.js");
      if (version !== S.version) { stopMic(); return; }
    } else if (mode === "wav") S.audioCtx = new AudioContext();
  } catch {
    stopMic();
    setText("consent-error", "Audio unavailable. Check microphone permission or choose text mode.");
    return;
  } finally { $("btn-start").disabled = false; }
  Object.assign(S, { mode, playing: false, stopping: false, paused: false, stopped: false,
    state: null, revisions: [], traces: [], frameTimes: new Map(), frames: 0,
    startedAt: performance.now() });
  $("live-card").replaceChildren();
  $("trace-list").replaceChildren();
  $("trace-box").open = false;
  $("typed-text").value = "";
  $("question").hidden = true;
  for (const id of ["notice", "mic-error", "caption", "backlog"]) setText(id, "");
  $("caption").hidden = false;
  $("h-rec").textContent = modes[mode];
  setText("replay-label", mode === "wav" ? "Prerecorded audio replay, processed by Miraaz during this take" :
    mode === "replay" ? "Sample text processed now" : "");
  $("typed-form").hidden = mode !== "typed";
  show("record");
  refreshStatus();
  $("elapsed").textContent = "0:00";
  S.timer = setInterval(() => {
    if (!S.paused && !S.stopping) $("elapsed").textContent = clock(performance.now() - S.startedAt);
  }, 500);
  S.poll = setInterval(health, 1500);
  const ws = new WebSocket("ws://" + location.host + "/ws");
  S.ws = ws;
  ws.onopen = () => {
    send({ type: "start", consent: true, dish: "gajar ka halwa", clips_allowed: clips, mode });
    if (mode === "wav") startReplay(ws, file);
    if (mode === "live") connectMic(ws);
  };
  ws.onmessage = event => {
    if (ws === S.ws && !S.stopped) onDelta(JSON.parse(event.data));
  };
  ws.onclose = () => {
    if (S.ws !== ws || S.stopped) return;
    finishUi();
    if (!$("notice").textContent) setText("notice", "Connection lost. Reopen Recipes to check incomplete work.");
  };
}
function transmit(ws, frame) {
  if (S.ws !== ws || S.stopped || ws.readyState !== WebSocket.OPEN) return;
  if ((S.paused || S.stopping) && !S.flushing) return;
  if (ws.bufferedAmount > 1024 * 1024) {
    send({ type: "buffer_full" });
    stopSession();
    return;
  }
  S.frameTimes.set(++S.frames, performance.now());
  S.frameTimes.delete(S.frames - 5600);
  ws.send(frame);
}
function connectMic(ws) {
  const src = S.audioCtx.createMediaStreamSource(S.stream);
  const node = new AudioWorkletNode(S.audioCtx, "pcm-worklet");
  S.node = node;
  node.port.onmessage = ev => {
    if (node !== S.node) return;
    if (ev.data === "flushed") S.flushDone?.(true);
    else transmit(ws, ev.data);
  };
  S.stream.getAudioTracks()[0].onended = () => {
    if (ws !== S.ws || S.stopping || S.stopped || S.paused) return;
    send({ type: "device_lost" });
    stopSession();
  };
  src.connect(node);
}
async function startReplay(ws, file) {
  const ctx = S.audioCtx;
  const current = () => S.ws === ws && !S.stopped && !S.stopping;
  try {
    const data = await file.arrayBuffer();
    const header = new TextDecoder().decode(data.slice(0, 12));
    if (!header.startsWith("RIFF") || !header.endsWith("WAVE")) throw Error();
    const audio = await ctx.decodeAudioData(data);
    if (audio.numberOfChannels !== 1) throw Error();
    await ctx.audioWorklet.addModule("pcm-worklet.js");
    if (!current()) return;
    const source = ctx.createBufferSource();
    // Pad the last worklet block so the final speech samples reach the server.
    source.buffer = ctx.createBuffer(1, audio.length + Math.ceil(ctx.sampleRate * .1), ctx.sampleRate);
    source.buffer.copyToChannel(audio.getChannelData(0), 0);
    const node = new AudioWorkletNode(ctx, "pcm-worklet");
    node.port.onmessage = ev => {
      transmit(ws, ev.data);
    };
    source.connect(node);
    source.connect(ctx.destination);
    source.onended = () => setTimeout(() => { if (current()) stopSession(); }, 100);
    source.start();
    S.playing = true;
    refreshStatus();
  } catch {
    if (!current()) return;
    setText("mic-error", "Could not replay audio. Choose a mono WAV file.");
    send({ type: "device_lost" }); stopSession();
  }
}

function flushMic() {
  if (S.flushing) return S.flushing;
  if (!S.node) return stopMic();
  const ws = S.ws;
  S.stream?.getTracks().forEach(t => t.stop());
  S.flushing = new Promise(resolve => {
    const timeout = setTimeout(() => resolve(false), 500);
    S.flushDone = () => { clearTimeout(timeout); resolve(true); };
    S.node.port.postMessage("flush");
  }).then(ok => {
    if (ws !== S.ws) return;
    if (!ok) send({type: "device_lost"});
    stopMic();
  });
  return S.flushing;
}
function stopMic() {
  S.stream?.getTracks().forEach(t => t.stop());
  S.audioCtx?.close().catch(() => {});
  S.stream = S.audioCtx = S.node = S.flushing = S.flushDone = null;
}
$("btn-pause").onclick = async () => {
  if (!S.paused) {
    S.paused = true;
    S.pauseTime = performance.now();
    if (S.mode === "live") {
      $("btn-pause").disabled = true;
      await flushMic();
      if (S.stopped || S.stopping) return;
    }
    if (S.mode === "wav") S.audioCtx.suspend();
    send({ type: "pause" });
  } else {
    const ws = S.ws;
    if (S.mode === "live") {
      $("btn-pause").disabled = true;
      try {
        const stream = await navigator.mediaDevices.getUserMedia({audio: { channelCount: 1 }});
        if (ws !== S.ws || S.stopping || S.stopped) { stream.getTracks().forEach(t => t.stop()); return; }
        S.stream = stream;
        S.audioCtx = new AudioContext();
        await S.audioCtx.audioWorklet.addModule("pcm-worklet.js");
        if (ws !== S.ws || S.stopping || S.stopped) return;
        connectMic(ws);
      } catch {
        if (ws !== S.ws) return;
        stopMic();
        setText("mic-error", "Microphone unavailable. Resume to retry or finish.");
        refreshStatus();
        return;
      }
    }
    if (S.mode === "wav") S.audioCtx.resume();
    setText("mic-error", "");
    S.startedAt += performance.now() - S.pauseTime;
    S.paused = false;
    send({ type: "resume" });
  }
  refreshStatus();
};
$("typed-form").onsubmit = ev => {
  ev.preventDefault();
  const inp = $("typed-text");
  if (inp.value.trim() && !S.paused && !S.stopping && S.state) {
    send({ type: "text", text: inp.value.trim() });
    inp.value = "";
  }
  inp.focus();
};
for (const choice of document.querySelectorAll("[name=mode]")) choice.onchange = modeChanged;
for (const id of ["nav-new", "record-recipe"]) $(id).onclick = newRecipe;
for (const id of ["cancel", "nav-list", "view-back"]) $(id).onclick = openList;
$("btn-stop").onclick = stopSession;
$("btn-start").onclick = startSession;
openList();
health();
