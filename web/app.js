import { el, button, clock, renderGuide, renderRecipe, renderTrace, silence, status } from "./recipe.js";

import { dish, initLanguage, kitchenCover, lang, question, reasonKey, setLanguage, t } from "./locale.js";

const $ = id => document.getElementById(id);
const S = { stopped: true, ws: null, stream: null, audioCtx: null, page: "", version: 0 };
let currentRecipe;
let deleting;
let rows = [];
let guideIndex = 0;
function message(id, key) {
  $(id).dataset.message = key;
  setText(id, t(key));
}
function coverPath(id) {
  return "sessions/" + encodeURIComponent(id) + "/cover";
}
const date = value => new Date(value).toLocaleString(lang, { dateStyle: "medium", timeStyle: "short" });

function setText(id, text) {
  $(id).textContent = text || "";
  $(id).hidden = !text;
}
function show(page) {
  S.page = page;
  $("nav-new").hidden = page !== "view";
  $("nav-list").hidden = page === "record";
  if (page !== "view") {
    $("backdrop").removeAttribute("src");
    $("backdrop").hidden = true;
  }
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
  $("btn-start").textContent = t(mode === "live" ? "allow" : "start");
}
function newRecipe(sample = false) {
  if (!S.stopped) return;
  const live = document.querySelector("[value=live]");
  const mode = sample ? "replay" : live.disabled ? "typed" : "live";
  document.querySelector('[value="' + mode + '"]').checked = true;
  document.querySelector('[name=clips][value=no]').checked = true;
  $("wav-file").value = "";
  message("consent-error", "");
  modeChanged();
  show("consent");
}
async function health() {
  try {
    const info = await api("health");
    $("runtime").textContent = (info.backend === "Rules" ? t("rules") : info.backend) +
      (info.agent_ready === false ? " " + t("unavailable") : "") + " · " + (info.speech || t("text"));
    if (info.speech && document.querySelector("[value=live]").disabled) {
      $("speech-help").hidden = true;
      for (const mode of ["live", "wav"]) document.querySelector('[value="' + mode + '"]').disabled = false;
      if (S.page === "list") document.querySelector("[value=live]").checked = true;
      modeChanged();
    }
    const busy = info.backlog || info.buffered_frames > 32;
    setText("backlog", !S.stopped && busy ?
      t(S.stopping ? "finishing" : S.paused ? "paused" : "listening") +
      " · " + t("backlog") + " " + info.backlog + " / " + info.buffered_frames : "");
  } catch { $("runtime").textContent = t("offline"); }
}
function renderList() {
  $("recipes").replaceChildren();
  $("empty").hidden = !!rows.length;
  $("empty-hint").hidden = !!rows.length;
  message("list-empty", rows.length ? "" : "empty");
  for (const row of rows) {
    const li = el("li");
    const b = button("", () => openRecipe(row.session_id));
    const thumb = el("img");
    const preset = kitchenCover(row.dish);
    thumb.src = row.has_cover ? "/api/" + coverPath(row.session_id) + "?thumbnail=true" :
      preset ? "kitchen/" + preset + ".webp" : "flower.svg";
    thumb.alt = "";
    thumb.loading = "lazy";
    if (!row.has_cover && !preset) thumb.className = "placeholder";
    const title = el("span", dish(row.dish));
    title.append(el("small", [date(row.started_at), t(row.mode), status(row),
      t("steps") + " · " + row.steps].filter(Boolean).join(" · ")));
    b.append(thumb, title);
    li.append(b);
    if (row.status !== "recording") {
      const remove = button(t("delete"), () => askDelete(row.session_id, row.dish), "danger");
      remove.setAttribute("aria-label", t("delete") + " " + dish(row.dish) + " " + date(row.started_at));
      li.append(remove);
    }
    $("recipes").append(li);
  }
}
async function openList() {
  show("list");
  const version = S.version;
  rows = [];
  $("recipes").replaceChildren();
  $("empty").hidden = false;
  $("empty-hint").hidden = true;
  message("list-empty", "loading");
  try {
    const data = await api("sessions");
    if (S.version !== version) return;
    rows = data;
    renderList();
  } catch { if (version === S.version) message("list-empty", "listError"); }
}
async function openRecipe(id) {
  show("view");
  const version = S.version;
  currentRecipe = null;
  $("view-card").replaceChildren();
  $("h-view").textContent = t("opening");
  $("view-info").textContent = "";
  $("backdrop").hidden = $("edit-photo").hidden = $("cook").hidden = true;
  $("view-mode").textContent = "";
  $("save").hidden = $("delete").hidden = $("saved-trace").hidden = true;
  message("view-error", "");
  try {
    const data = await api("sessions/" + id);
    if (version !== S.version) return;
    currentRecipe = data;
    updatePhoto(data);
    $("saved-trace").open = false;
    renderSaved();
  } catch { if (version === S.version) message("view-error", "openError"); }
}
function renderSaved() {
  const data = currentRecipe;
  const version = S.version;
  const id = data.state.session_id;
  $("h-view").textContent = dish(data.state.dish);
  $("view-mode").textContent = [t(data.mode || data.origin), status(data)].filter(Boolean).join(" · ");
  $("view-info").textContent = [data.saved_at ? date(data.saved_at) : t("check"),
    t("steps") + " · " + data.state.steps.length].join("   /   ");
  $("edit-photo").hidden = !data.saved_at;
  $("edit-photo").querySelector("span").textContent = t($("backdrop").hidden ? "photo" : "changePhoto");
  $("cook").hidden = !data.saved_at || !data.state.steps.length;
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
          message("view-error", "retry");
          for (const b of actions.children) b.disabled = false;
        }
      });
      $("view-card").append(el("p", question(q, data.state)), actions);
    }
  }
  $("saved-trace").hidden = !data.attempts?.length;
  renderTrace($("saved-attempts"), data.attempts || []);
  $("save").hidden = !!data.saved_at || !data.state.stopped || !data.status;
  $("save").textContent = t(data.status === "incomplete" ? "savePartial" : "save");
  $("delete").hidden = !data.state.stopped || !data.status;
}
$("save").onclick = async () => {
  const data = currentRecipe;
  $("save").disabled = true;
  try {
    await api("sessions/" + data.state.session_id + "/save", { method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ revision: data.state.revision, incomplete: data.status === "incomplete" }) });
    if (data === currentRecipe && S.page === "view") await openRecipe(data.state.session_id);
    $("announce").textContent = t("saved");
  } catch (err) { message("view-error", "retry"); }
  finally { $("save").disabled = false; }
};
function askDelete(id, name) {
  silence();
  deleting = id;
  $("delete-name").textContent = dish(name);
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
    $("question-text").textContent = "";
    $("h-view").textContent = "";
    $("typed-text").value = "";
    $("wav-file").value = "";
    Object.assign(S, { state: null, revisions: [], traces: [], question: null });
    await openList();
    $("announce").textContent = t("deleted");
  } catch {
    $("empty").hidden = false;
    message(S.page === "view" ? "view-error" : "list-empty", "error");
  }
};

function send(msg) {
  if (S.ws?.readyState === WebSocket.OPEN) S.ws.send(JSON.stringify(msg));
}
function refreshStatus() {
  const busy = !S.state || S.stopped || S.stopping;
  $("listen-state").textContent = t(S.stopped ? "stopped" : S.stopping ? "finishing" :
    S.paused ? "paused" : !S.state ? "connecting" :
    ({live: "listening", typed: "ready", replay: "replaying", wav: S.playing ? "playing" : "loadWav"})[S.mode]);
  $("btn-pause").textContent = t(S.paused ? "resume" : "pause");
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
  $("question-text").textContent = question(q, S.state);
  $("question-hint").textContent = t(S.mode === "typed" ? "hintType" : S.mode === "live" ? "hintLive" : "hintReplay");
  addChoices(actions, q, S.state, send);
}
function addChoices(actions, q, state, submit) {
  const choose = (value, label) => actions.append(button(label, () => {
    submit({ type: "choose", question_id: q.id, choice: value, revision: state.revision });
    for (const b of actions.children) b.disabled = true;
  }, value === "skip" ? "" : "primary"));
  if (q.kind === "cue" && q.pending_proposal_json) choose("confirm", t("attach"));
  for (const option of q.options) {
    const st = state.steps.find(s => s.id === option);
    choose(option, st ? t("step") + " " + st.ord + " · " + t(st.ingredient) : t(option));
  }
  choose("skip", t("skip"));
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
      $("announce").textContent = change.op === "correct" ? t("corrected") + " " + t(change.field) + " · " + change.new_value :
        change.op === "answer" ? t("answered") : t("updated");
    }
    if (S.state.stopped) {
      finishUi();
      openRecipe(S.state.session_id);
    }
  }
  if (d.type === "utterance") {
    $("caption").textContent = d.utterance?.text || "";
    message("notice", "");
  } else if (d.type === "notice") setText("notice", d.text);
  else if (d.type === "pending" || d.type === "rejected") {
    message("notice", d.reason === "fragment" ? "fragment" : "needs");
  } else if (d.type === "error") {
    const key = reasonKey(d.reason);
    message("notice", key === "partial" ? "error" : key);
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
  if (mode === "wav" && !file) return message("consent-error", "wavError");
  message("consent-error", "");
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
    message("consent-error", "micError");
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
  for (const id of ["notice", "mic-error", "caption", "backlog"]) message(id, "");
  $("caption").hidden = false;
  $("h-rec").textContent = t(mode);
  message("replay-label", mode === "wav" ? "wavLabel" : mode === "replay" ? "replayLabel" : "");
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
    if (!$("notice").textContent) message("notice", "lost");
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
    message("mic-error", "wavError");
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
        message("mic-error", "micRetry");
        refreshStatus();
        return;
      }
    }
    if (S.mode === "wav") S.audioCtx.resume();
    message("mic-error", "");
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
for (const id of ["nav-new", "record-recipe"]) $(id).onclick = () => newRecipe();
$("sample").onclick = () => newRecipe(true);
for (const id of ["cancel", "view-back"]) $(id).onclick = openList;
$("btn-stop").onclick = stopSession;
$("btn-start").onclick = startSession;


function updatePhoto(data) {
  const image = $("backdrop");
  const preset = kitchenCover(data.state.dish);
  image.hidden = !data.has_cover && !preset;
  if (data.has_cover) image.src = "/api/" + coverPath(data.state.session_id) + "?v=" + Date.now();
  else if (preset) image.src = "kitchen/" + preset + ".webp";
  else image.removeAttribute("src");
  $("edit-photo").querySelector("span").textContent = t(image.hidden ? "photo" : "changePhoto");
}
$("backdrop").onerror = () => { $("backdrop").hidden = true; };
$("edit-photo").onclick = () => {
  message("photo-error", "");
  $("remove-photo").hidden = !currentRecipe.has_cover;
  $("remove-photo").textContent = t(kitchenCover(currentRecipe.state.dish) ? "resetPhoto" : "removePhoto");
  $("photos").showModal();
};
$("photo-cancel").onclick = () => $("photos").close();
$("upload").onclick = () => $("file").click();
$("remove-photo").onclick = () => changePhoto(null);
$("file").onchange = () => {
  const photo = $("file").files[0];
  $("file").value = "";
  if (photo) changePhoto(photo);
};
const kitchen = ["palak", "nihari", "thali", "lemon", "greens", "kadhai", "rice"];
let photoIndex = 0;
function showPhoto(index) {
  photoIndex = (index + kitchen.length) % kitchen.length;
  const key = kitchen[photoIndex];
  $("photo-large").src = "kitchen/" + key + ".webp";
  $("photo-large").alt = t(key);
  $("photo-label").textContent = t(key) + " · " + (photoIndex + 1) + " / " + kitchen.length;
}
for (const portrait of document.querySelectorAll("[data-gallery]")) {
  portrait.onclick = () => {
    showPhoto(kitchen.indexOf(portrait.dataset.gallery));
    $("gallery").showModal();
  };
}
$("gallery-prev").onclick = () => showPhoto(photoIndex - 1);
$("gallery-next").onclick = () => showPhoto(photoIndex + 1);
$("close-gallery").onclick = () => $("gallery").close();
$("gallery").onkeydown = event => {
  if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
    event.preventDefault();
    showPhoto(photoIndex + ((event.key === "ArrowRight") === (lang !== "ur") ? 1 : -1));
  }
};
for (const key of kitchen) {
  const b = button("", () => changePhoto(key));
  const photo = el("img");
  photo.alt = "";
  photo.loading = "lazy";
  photo.src = "kitchen/" + key + ".webp";
  b.dataset.label = key;
  b.append(photo);
  $("examples").append(b);
}
async function changePhoto(photo) {
  const data = currentRecipe;
  const dialog = $("photos");
  const buttons = dialog.querySelectorAll("button");
  for (const b of buttons) b.disabled = true;
  try {
    if (typeof photo === "string") {
      const result = await fetch("kitchen/" + photo + ".webp");
      if (!result.ok) throw Error();
      photo = await result.blob();
    }
    if (photo?.size > 8388608) throw Error();
    await api(coverPath(data.state.session_id), photo ? {method: "PUT", body: photo} : {method: "DELETE"});
    if (data !== currentRecipe || S.page !== "view") return;
    data.has_cover = !!photo;
    updatePhoto(data);
    dialog.close();
    $("announce").textContent = t("changeDone");
  } catch { message("photo-error", "photoError"); }
  finally {
    for (const b of buttons) b.disabled = false;
    if (dialog.open) $("upload").focus();
    else if (S.page === "view" && data === currentRecipe) $("edit-photo").focus();
  }
}
function moveGuide(index) {
  silence();
  const total = currentRecipe.state.steps.length;
  if (index >= total) return $("guide").close();
  guideIndex = Math.max(0, index);
  renderGuide($("guide-step"), currentRecipe, guideIndex);
  $("previous").disabled = guideIndex === 0;
  $("next").textContent = t(guideIndex === total - 1 ? "finish" : "next");
  $("guide").scrollTop = 0;
}
$("cook").onclick = () => {
  $("guide-title").textContent = dish(currentRecipe.state.dish);
  moveGuide(0);
  $("guide").showModal();
};
$("previous").onclick = () => moveGuide(guideIndex - 1);
$("next").onclick = () => moveGuide(guideIndex + 1);
$("close-guide").onclick = () => $("guide").close();
$("guide").onkeydown = event => {
  if (event.key === "ArrowRight" || event.key === "ArrowLeft") {
    event.preventDefault();
    moveGuide(guideIndex + ((event.key === "ArrowRight") === (lang !== "ur") ? 1 : -1));
  }
};
$("guide").onclose = () => { silence(); $("guide-step").replaceChildren(); };

$("language").onchange = event => {
  silence();
  setLanguage(event.target.value);
  for (const el of document.querySelectorAll("[data-message]:not([hidden])")) message(el.id, el.dataset.message);
  if (S.page === "list" && rows.length) renderList();
  if (S.page === "consent") modeChanged();
  if (S.page === "record") {
    $("h-rec").textContent = t(S.mode);
    if (S.state) renderRecipe($("live-card"), S.state, S.revisions);
    renderQuestion();
    refreshStatus();
  }
  if (S.page === "view" && currentRecipe) renderSaved();
  health();
};
$("nav-list").onclick = () => {
  if (S.page !== "list") return openList();
  $("library").focus();
  $("library").scrollIntoView();
};
initLanguage();
openList();
health();
