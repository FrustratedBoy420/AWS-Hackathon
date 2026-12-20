// T11 keyboard check: walks every mock state with real key presses (Tab, Shift+Tab, Enter, Space,
// arrows, Escape) sent through the Chrome DevTools Protocol to headless Edge or Chrome.
// It supports Sachi's manual keyboard walk-through but does not replace it (no screen reader, no
// human judgement of focus order).
//
// Usage, from the repository root (Node 22+):
//   node docs/qa/mock-keyboard-check.mjs web/mock/index.html <scratch folder>/kbd.json
// Set EDGE to the browser executable if it is not in the default Windows location.
// Writes a JSON report and prints a summary. Reads only the local mock; no network.
import { spawn } from 'node:child_process';
import { writeFileSync, rmSync, mkdirSync } from 'node:fs';
import { pathToFileURL } from 'node:url';
import path from 'node:path';

if (process.argv.length < 4) { console.error('usage: node docs/qa/mock-keyboard-check.mjs <mock index.html> <out.json>'); process.exit(2); }
const MOCK = pathToFileURL(path.resolve(process.argv[2])).href;
const OUT = path.resolve(process.argv[3]);
const EDGE = process.env.EDGE || 'C:\\Program Files (x86)\\Microsoft\\Edge\\Application\\msedge.exe';
const PORT = 9339;
const PROFILE = path.join(path.dirname(OUT), 'prof-kbd');
const STATES = ['S0','home-empty','home-delete','S1','consent-denied','S2','S3','S4','S5','S6','S7','S8','q-confirm','q-ambiguous-target','q-ambiguous-dahi','rec-paused','rec-catching-up','rec-agent-pending','rec-gap','rec-mic-lost','rec-stopping','rec-stop-incomplete','S9','recipe-clips','recipe-text-only','recipe-unavailable','recipe-incomplete'];
const RUNS = [{ w: 1280, h: 900, lang: 'hi' }, { w: 360, h: 800, lang: 'hi' }, { w: 1280, h: 900, lang: 'en' }];
const sleep = ms => new Promise(r => setTimeout(r, ms));

rmSync(PROFILE, { recursive: true, force: true }); mkdirSync(PROFILE, { recursive: true });
const edge = spawn(EDGE, ['--headless=new', '--disable-gpu', '--no-first-run', '--allow-file-access-from-files',
  '--force-prefers-reduced-motion', `--remote-debugging-port=${PORT}`, `--user-data-dir=${PROFILE}`, 'about:blank'], { stdio: 'ignore' });

let target;
for (let i = 0; i < 60 && !target; i++) {
  try { target = (await (await fetch(`http://127.0.0.1:${PORT}/json/list`)).json()).find(t => t.type === 'page'); } catch { /* not up yet */ }
  if (!target) await sleep(250);
}
if (!target) { edge.kill(); throw new Error('Edge DevTools endpoint not reachable'); }
const ws = new WebSocket(target.webSocketDebuggerUrl);
await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
let seq = 0; const pending = new Map(); const loads = [];
ws.onmessage = ev => { const m = JSON.parse(ev.data); if (m.id && pending.has(m.id)) { pending.get(m.id)(m); pending.delete(m.id); } else if (m.method === 'Page.loadEventFired') { loads.splice(0).forEach(f => f()); } };
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; pending.set(id, m => m.error ? rej(new Error(method + ': ' + m.error.message)) : res(m.result)); ws.send(JSON.stringify({ id, method, params })); });
const evaluate = async expr => { const r = await send('Runtime.evaluate', { expression: expr, returnByValue: true, awaitPromise: true }); if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception?.description || r.exceptionDetails.text); return r.result.value; };
const KEYS = { Tab: 9, Enter: 13, ' ': 32, Escape: 27, ArrowDown: 40, ArrowUp: 38 };
async function press(key, shift = false) {
  const code = key === ' ' ? 'Space' : key; const vk = KEYS[key];
  const base = { key, code, windowsVirtualKeyCode: vk, nativeVirtualKeyCode: vk, modifiers: shift ? 8 : 0 };
  await send('Input.dispatchKeyEvent', { type: key.startsWith('Arrow') ? 'keyDown' : 'rawKeyDown', ...base });
  if (key === 'Enter' || key === ' ') await send('Input.dispatchKeyEvent', { type: 'char', text: key === 'Enter' ? '\r' : ' ', ...base });
  await send('Input.dispatchKeyEvent', { type: 'keyUp', ...base });
  await sleep(40);
}
await send('Page.enable'); await send('Runtime.enable');
await send('Emulation.setEmulatedMedia', { features: [{ name: 'prefers-reduced-motion', value: 'reduce' }] });

let loadN = 0;
async function open(state, run) {
  await send('Emulation.setDeviceMetricsOverride', { width: run.w, height: run.h, deviceScaleFactor: 1, mobile: false });
  const loaded = new Promise(r => loads.push(r));
  await send('Page.navigate', { url: `${MOCK}?r=${++loadN}#state=${state}` });
  await loaded; await sleep(350);
  await evaluate(`(()=>{const b=document.querySelector('[data-lang="${run.lang}"]'); if(b && document.documentElement.getAttribute('data-ui-lang')!=='${run.lang}') b.click(); return document.documentElement.getAttribute('data-ui-lang');})()`);
  await sleep(150);
}

// In-page helpers, installed after each navigation.
const HELPERS = String.raw`(()=>{ if (window.__k) return;
const SEL='a[href],area[href],button,input:not([type=hidden]),select,textarea,summary,iframe,audio[controls],video[controls],[contenteditable=""],[contenteditable=true],[tabindex]';
const desc=e=>{ if(!e||e===document.body) return 'BODY'; if(e.tagName==='SUMMARY') return 'summary('+((e.parentElement&&e.parentElement.id)||'testing-card')+')'; return e.id?('#'+e.id):(e.tagName.toLowerCase()+(e.className&&typeof e.className==='string'?'.'+e.className.trim().split(/\s+/)[0]:'')+(e.getAttribute('data-lang')?'[data-lang='+e.getAttribute('data-lang')+']':'')+(e.getAttribute('data-go')?'[data-go='+e.getAttribute('data-go')+']':'')+(e.getAttribute('data-nav')?'[data-nav='+e.getAttribute('data-nav')+']':'')+(e.closest('#sidebar')&&e.classList.contains('seg-btn')?'(sidebar)':'')); };
const modal=()=>{ const d=document.querySelector('dialog[open]'); return d && d.matches(':modal') ? d : null; };
const rendered=e=>{ if(!e.getClientRects().length) return false; const cs=getComputedStyle(e); return cs.visibility!=='hidden' && cs.display!=='none'; };
const inClosedDetails=e=>{ const d=e.closest('details:not([open])'); return d && !(e.tagName==='SUMMARY' && e.parentElement===d); };
function expected(){ const m=modal(); const out=[]; const seenRadio=new Set();
  for(const e of document.querySelectorAll(SEL)){ if(e.tabIndex<0||e.disabled||!rendered(e)||e.closest('[inert]')||inClosedDetails(e)) continue;
    if(m && !m.contains(e)) continue;
    if(e.type==='radio' && e.name){ if(seenRadio.has(e.name)) continue; const g=[...document.querySelectorAll('input[type=radio][name="'+e.name+'"]')].filter(r=>!r.disabled&&rendered(r));
      const pick=g.find(r=>r.checked)||g[0]; seenRadio.add(e.name); out.push(pick); continue; }
    out.push(e); }
  return out; }
function name(e){ const l=e.getAttribute('aria-label'); if(l&&l.trim()) return l.trim(); const lb=e.getAttribute('aria-labelledby');
  if(lb){ const t=lb.split(/\s+/).map(id=>document.getElementById(id)).filter(Boolean).map(x=>x.innerText||x.textContent).join(' ').trim(); if(t) return t; }
  if(e.labels&&e.labels.length){ const t=[...e.labels].map(x=>x.innerText).join(' ').trim(); if(t) return t; }
  const t=(e.innerText||'').trim(); if(t) return t; return (e.getAttribute('title')||e.getAttribute('alt')||'').trim(); }
const sty=e=>{ if(!e) return null; const c=getComputedStyle(e); return {o:c.outlineStyle+' '+c.outlineWidth+' '+c.outlineColor, ow:parseFloat(c.outlineWidth)||0, os:c.outlineStyle, oc:c.outlineColor, sh:c.boxShadow, bc:c.borderTopColor+c.borderBottomColor}; };
function bg(e){ for(let x=e.parentElement;x;x=x.parentElement){ const c=getComputedStyle(x); if(c.backgroundImage&&c.backgroundImage!=='none') return null; const m=c.backgroundColor.match(/[\d.]+/g); if(m && (m.length<4 || +m[3]>0.99)) return m.slice(0,3).map(Number); } return [255,255,255]; }
const lum=rgb=>{ const f=v=>{v/=255; return v<=0.03928? v/12.92 : Math.pow((v+0.055)/1.055,2.4);}; return 0.2126*f(rgb[0])+0.7152*f(rgb[1])+0.0722*f(rgb[2]); };
const ratio=(a,b)=>{ const x=lum(a), y=lum(b); return (Math.max(x,y)+0.05)/(Math.min(x,y)+0.05); };
window.__k={ desc, modal, expected, name, sty, rest:new Map(),
  snapRest(){ for(const e of expected()){ this.rest.set(e,{self:sty(e),choice:sty(e.closest('.choice'))}); } },
  start(){ let s=document.getElementById('__kstart'); if(!s){ s=document.createElement('span'); s.id='__kstart'; s.tabIndex=-1; document.body.prepend(s);} if(!modal()){ s.focus(); } return desc(document.activeElement); },
  now(){ const e=document.activeElement; if(!e||e===document.body||e.id==='__kstart') return {d:desc(e), body:true};
    const r=e.getBoundingClientRect(); const rest=this.rest.get(e)||{self:null,choice:null}; const f=sty(e), fc=sty(e.closest('.choice'));
    let ind=null, col=null;
    if(f.os!=='none' && f.ow>=2 && (!rest.self || rest.self.o!==f.o)) { ind='outline '+f.ow+'px'; col=f.oc; }
    else if(fc && fc.os!=='none' && fc.ow>=2 && (!rest.choice || rest.choice.o!==fc.o)) { ind='choice outline '+fc.ow+'px'; col=fc.oc; }
    else if(f.sh!=='none' && (!rest.self || rest.self.sh!==f.sh)) ind='box-shadow';
    else if(rest.self && rest.self.bc!==f.bc) ind='border colour only';
    let cr=null; if(col){ const m=col.match(/[\d.]+/g).map(Number); const b=bg(e); if(b) cr=Math.round(ratio(m.slice(0,3),b)*100)/100; }
    return { d:desc(e), body:false, fv:e.matches(':focus-visible'), ind, cr, name:name(e), ah:!!e.closest('[aria-hidden="true"]'),
      vis:r.width>0&&r.height>0&&getComputedStyle(e).visibility!=='hidden', offX:(r.right<=0||r.left>=innerWidth), w:Math.round(r.width), h:Math.round(r.height),
      inModal: modal()? modal().contains(e) : null };
  },
  expectedList(){ return expected().map(desc); },
  focusDesc(d){ const e=expected().find(x=>desc(x)===d); if(e){ e.focus(); } return desc(document.activeElement); },
  info(){ return { lang:document.documentElement.getAttribute('data-ui-lang'), sbOpen:document.documentElement.classList.contains('sb-open')||document.body.classList.contains('sb-open'), modal:!!modal() }; }
}; })()`;

async function walk(maxPress = 120) {
  await evaluate(HELPERS); await evaluate('__k.snapRest()');
  const startAt = await evaluate('__k.start()');
  const seen = []; let bodies = 0;
  const pre = await evaluate('__k.now()');
  const preModal = (await evaluate('__k.info()')).modal && !pre.body ? pre : null;
  for (let i = 0; i < maxPress; i++) {
    await press('Tab'); const n = await evaluate('__k.now()');
    if (n.body) { if (++bodies >= 2) break; continue; }
    if (seen.length && n.d === seen[0].d) break;
    if (preModal && n.d === preModal.d) { seen.push(n); continue; }
    if (seen.some(s => s.d === n.d)) { seen.push({ ...n, repeat: true }); break; }
    seen.push(n);
  }
  return { startAt, seen, expected: await evaluate('__k.expectedList()'), info: await evaluate('__k.info()') };
}

const results = { runs: [], scenarios: [] };
let failed = 0;
for (const run of RUNS) {
  for (const st of STATES) {
    await open(st, run);
    const r = await walk();
    const reached = new Set(r.seen.map(s => s.d));
    const problems = [];
    for (const e of r.expected) if (!reached.has(e)) problems.push('unreachable ' + e);
    for (const s of r.seen) {
      if (s.repeat) problems.push('focus loop/repeat at ' + s.d);
      if (!r.expected.includes(s.d)) problems.push('reached but not expected ' + s.d);
      if (!s.ind) problems.push('no visible focus indicator ' + s.d);
      if (!s.fv) problems.push('not :focus-visible ' + s.d);
      if (!s.name) problems.push('no accessible name ' + s.d);
      if (s.ah) problems.push('inside aria-hidden ' + s.d);
      if (!s.vis) problems.push('invisible when focused ' + s.d);
      if (s.offX) problems.push('off-screen horizontally ' + s.d);
      if (s.cr !== null && s.cr < 3) problems.push('focus outline contrast ' + s.cr + ' ' + s.d);
      if (r.info.modal && s.inModal === false) problems.push('focus escaped modal ' + s.d);
    }
    results.runs.push({ run: `${run.w}-${run.lang}`, state: st, stops: r.seen.length, expected: r.expected.length, order: r.seen.map(s => s.d), minContrast: Math.min(...r.seen.map(s => s.cr ?? 99)), indicators: [...new Set(r.seen.map(s => s.ind))], problems, info: r.info });
  }
}

// Scenarios with real keys
async function scenario(name, fn) { try { const checks = await fn(); results.scenarios.push({ name, checks }); } catch (e) { results.scenarios.push({ name, checks: [['error ' + e.message, false]] }); } }
const tabTo = async (id, max = 60) => { for (let i = 0; i < max; i++) { await press('Tab'); if (await evaluate('document.activeElement && document.activeElement.id') === id) return true; } return false; };
const active = () => evaluate('document.activeElement ? (document.activeElement.id || document.activeElement.tagName) : null');

await scenario('Skip link is first and moves focus to main', async () => {
  await open('S0', RUNS[0]); await evaluate(HELPERS); await evaluate('__k.start()');
  await press('Tab'); const first = await active(); await press('Enter'); await sleep(100);
  const after = await evaluate('(()=>{const a=document.activeElement; const m=document.getElementById("main"); return {id:a&&(a.id||a.tagName), inMain: !!(m && (a===m || m.contains(a))), hash: location.hash};})()');
  return [['first Tab stop is the skip link (' + first + ')', first === 'skip-main'], ['Enter moves focus into main (' + after.id + ')', after.inMain]];
});
await scenario('Consent choice by keyboard (Space, arrows) enables Start', async () => {
  await open('S1', RUNS[0]); await evaluate(HELPERS); await evaluate('__k.start()');
  const radios = await evaluate('[...document.querySelectorAll("input[type=radio]")].filter(r=>r.getClientRects().length).map(r=>r.id)');
  const startDisabled0 = await evaluate('(()=>{const b=[...document.querySelectorAll("button")].find(b=>/consent-start|start/.test(b.id)); return b ? [b.id, b.disabled || b.getAttribute("aria-disabled")==="true"] : null;})()');
  const reached = await tabTo(radios[0]);
  await press(' '); const checked0 = await evaluate(`document.getElementById("${radios[0]}").checked`);
  await press('ArrowDown'); const nowId = await active(); const checked1 = radios[1] ? await evaluate(`document.getElementById("${radios[1]}").checked`) : null;
  const startDisabled1 = await evaluate(`(()=>{const b=document.getElementById("${startDisabled0 && startDisabled0[0]}"); return b ? (b.disabled || b.getAttribute("aria-disabled")==="true") : null;})()`);
  return [['Tab reaches the first choice (' + radios[0] + ')', reached], ['Space selects it', checked0 === true], ['ArrowDown moves to and selects the second choice (' + nowId + ')', nowId === radios[1] && checked1 === true],
    ['Start was unavailable before a choice (' + (startDisabled0 && startDisabled0[0]) + ')', !!(startDisabled0 && startDisabled0[1])], ['Start is available after the choice', startDisabled1 === false]];
});
await scenario('Delete dialog: focus starts on Keep, Tab stays inside, Escape returns focus', async () => {
  await open('S0', RUNS[0]); await evaluate(HELPERS); await evaluate('__k.start()');
  const reached = await tabTo('home-delete-1'); await press('Enter'); await sleep(150);
  const first = await active(); const inside = [];
  for (let i = 0; i < 6; i++) { await press('Tab'); inside.push(await evaluate('(()=>{const d=document.querySelector("dialog[open]"); const a=document.activeElement; return !d || a===document.body ? "none" : (d.contains(a) ? "in" : "out");})()')); }
  await press('Escape'); await sleep(150); const back = await active(); const open_ = await evaluate('!!document.querySelector("dialog[open]")');
  return [['Tab reaches Delete', reached], ['dialog opens with focus on Keep it (' + first + ')', first === 'home-delete-no'], ['6 Tabs stay inside the dialog (' + inside.join(',') + ')', inside.every(x => x !== 'out')],
    ['Escape closes it', open_ === false], ['focus returns to Delete (' + back + ')', back === 'home-delete-1']];
});
await scenario('Question card: Skip by Enter moves focus to the note', async () => {
  await open('S7', RUNS[0]); await evaluate(HELPERS); await evaluate('__k.start()');
  const reached = await tabTo('q-skip'); await press('Enter'); await sleep(200); const a = await active();
  return [['Tab reaches Skip', reached], ['Enter on Skip moves focus to the note (' + a + ')', a === 'q-note']];
});
await scenario('Phone width: menu opens by keyboard, traps focus, Escape closes and returns focus', async () => {
  await open('S0', RUNS[1]); await evaluate(HELPERS); await evaluate('__k.start()');
  const reached = await tabTo('sb-open'); await press('Enter'); await sleep(250);
  const st = await evaluate('(()=>{const sb=document.getElementById("sidebar"); const a=document.activeElement; return {open: document.documentElement.classList.contains("sb-open")||document.body.classList.contains("sb-open"), inSb: !!(sb && sb.contains(a)), id: a && (a.id||a.tagName)};})()');
  const where = []; for (let i = 0; i < 25; i++) { await press('Tab'); where.push(await evaluate('(()=>{const sb=document.getElementById("sidebar"); const a=document.activeElement; return a===document.body ? "body" : (sb.contains(a) ? "in" : (a.id||a.tagName));})()')); }
  await press('Escape'); await sleep(250);
  const end = await evaluate('(()=>{const a=document.activeElement; return {open: document.documentElement.classList.contains("sb-open")||document.body.classList.contains("sb-open"), id: a && (a.id||a.tagName)};})()');
  const outside = where.filter(x => x !== 'in' && x !== 'body');
  return [['Tab reaches the menu button', reached], ['Enter opens the menu and moves focus into it (' + st.id + ')', st.open && st.inSb], ['25 Tabs stay inside the menu (outside: ' + (outside.join(',') || 'none') + ')', outside.length === 0],
    ['Escape closes the menu', end.open === false], ['focus returns to the menu button (' + end.id + ')', end.id === 'sb-open']];
});
await scenario('Shift+Tab walks the same stops backwards (S9, 1280)', async () => {
  await open('S9', RUNS[0]); const fwd = await walk(); const ids = fwd.seen.map(s => s.d);
  await evaluate('__k.focusDesc(' + JSON.stringify(ids[ids.length - 1]) + ')');
  const back = []; for (let i = 0; i < ids.length - 1; i++) { await press('Tab', true); back.push((await evaluate('__k.now()')).d); }
  const expect = ids.slice(0, -1).reverse();
  return [['backward order matches forward order reversed (' + ids.length + ' stops)', JSON.stringify(back) === JSON.stringify(expect)]];
});

writeFileSync(OUT, JSON.stringify(results, null, 1));
ws.close(); edge.kill();
const probs = results.runs.filter(r => r.problems.length);
console.log('state runs', results.runs.length, 'with problems', probs.length);
for (const p of probs.slice(0, 40)) console.log(' ', p.run, p.state, p.problems.slice(0, 6).join(' | '));
for (const s of results.scenarios) for (const [t, ok] of s.checks) console.log((ok ? 'PASS ' : 'FAIL ') + s.name + ': ' + t);
failed = results.runs.reduce((n, r) => n + r.problems.length, 0) + results.scenarios.flatMap(x => x.checks).filter(c => !c[1]).length;
console.log(failed ? `RESULT: ${failed} problem(s)` : 'RESULT: all keyboard checks passed');
process.exitCode = failed ? 1 : 0;
