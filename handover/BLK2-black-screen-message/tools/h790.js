// BLK2 offline harness for recipe 790. usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) h790.js <code.js> <out.txt> [--mutants]
// Runs a small model of the engine's frame paths (copied from WebMain93.java / WebMods93.java: wrapFrameCallback's JS
// text verbatim, pumpFrame's early returns, reloadWithWebGl's line, Reload.fail's line + jsReloadError box, the context
// loss guard's line and restore -> reload) in a vm with a fake DOM, virtual clock and stand-in GPU/GL prototypes.
// Each scenario runs twice: without 790 and with 790 loaded first. The engine-visible trace (rAF calls, GPU/GL calls with
// arguments and return values, timers, reload calls, console lines in order) must be identical, and the message must
// show / hide at the checkpoints.
'use strict';
const fs = require('fs'), vm = require('vm');
const [codeFile, outFile] = process.argv.slice(2, 4);
const MUT = process.argv.includes('--mutants');
const CODE = fs.readFileSync(codeFile, 'utf8');
const out = [];
const say = s => { out.push(s); };

function makeWorld(withCode) {
  const trace = [];
  let t = 0, tid = 0;
  const timers = [];
  const listeners = {};          // window listeners: type -> [{f, capture}]
  const docListeners = {};
  function El(tag) {
    const e = { tagName: String(tag).toUpperCase(), children: [], parentNode: null, attrs: {}, style: {}, _text: '', id: '',
      setAttribute(k, v) { this.attrs[k] = String(v); }, getAttribute(k) { return this.attrs[k]; },
      appendChild(c) { if (c.parentNode) c.parentNode.removeChild(c); c.parentNode = this; this.children.push(c); return c; },
      removeChild(c) { const i = this.children.indexOf(c); if (i >= 0) this.children.splice(i, 1); c.parentNode = null; return c; },
      focus() {}, click() { this.onclick && this.onclick(); } };
    Object.defineProperty(e, 'textContent', { get() { return this._text + this.children.map(c => c.textContent).join(' '); },
      set(v) { this._text = String(v); this.children.forEach(c => c.parentNode = null); this.children = []; } });
    Object.defineProperty(e.style, 'cssText', { set(v) { e._css = v; }, get() { return e._css || ''; } });
    return e;
  }
  const body = El('body'), html = El('html');
  html.appendChild(body);
  const canvas = El('canvas'); canvas.id = 'game_frame'; body.appendChild(canvas);
  const other = El('canvas'); other.id = 'panorama';
  function all(root, f, acc) { (root.children || []).forEach(c => { if (f(c)) acc.push(c); all(c, f, acc); }); return acc; }
  const document = { hidden: false, readyState: 'complete', body, documentElement: html, fullscreenElement: null,
    createElement: El,
    querySelectorAll(sel) { const m = /^\[role="(\w+)"\]$/.exec(sel); return m ? all(html, c => c.attrs.role === m[1], []) : []; },
    querySelector() { return null; },
    addEventListener(k, f) { (docListeners[k] = docListeners[k] || []).push(f); }, exitPointerLock() {} };
  const lines = [];
  const rawConsole = {};
  ['log', 'info', 'warn', 'error', 'debug'].forEach(k => { rawConsole[k] = function () { const s = Array.prototype.map.call(arguments, String).join(' '); lines.push(k + ' ' + s); trace.push('console.' + k + ' ' + s); }; });
  function GPUCanvasContext() {} GPUCanvasContext.prototype.getCurrentTexture = function () { trace.push('gpu.getCurrentTexture ' + this.canvas.id + ' n' + arguments.length); return { tex: this.canvas.id + '#' + trace.length }; };
  function WebGL2RenderingContext() {} WebGL2RenderingContext.prototype.clear = function (m) { trace.push('gl.clear ' + this.canvas.id + ' ' + m); return undefined; };
  const reloads = [];
  const G = {
    console: rawConsole, document, performance: { now: () => t },
    setTimeout(f, ms) { const id = ++tid; timers.push({ id, at: t + (ms | 0), f, every: 0 }); if (withCode !== null) trace.push('setTimeout ' + (ms | 0)); return id; },
    setInterval(f, ms) { const id = ++tid; timers.push({ id, at: t + ms, f, every: ms }); return id; },
    clearInterval(id) { const i = timers.findIndex(x => x.id === id); if (i >= 0) timers.splice(i, 1); },
    clearTimeout(id) { G.clearInterval(id); },
    requestAnimationFrame(f) { trace.push('rAF'); timers.push({ id: ++tid, at: t + 16, f, every: 0, raf: true }); return tid; },
    addEventListener(k, f, c) { (listeners[k] = listeners[k] || []).push(f); },
    location: { reload() { reloads.push(t); trace.push('location.reload'); }, search: '' },
    GPUCanvasContext, WebGL2RenderingContext,
  };
  G.window = G; G.globalThis = G;
  // engine timers (setTimeout) are traced; 790's own setInterval is not engine-visible and not traced.
  const realSetTimeout = G.setTimeout;
  G.setTimeout = function (f, ms) { trace.push('setTimeout ' + (ms | 0)); const id = ++tid; timers.push({ id, at: t + (ms | 0), f, every: 0 }); return id; };
  void realSetTimeout;
  const ctx = vm.createContext(G);
  if (withCode) vm.runInContext(withCode, ctx, { filename: 'blk2.js' });
  const gpuCtx = new G.GPUCanvasContext(); gpuCtx.canvas = canvas;
  const glCtx = new G.WebGL2RenderingContext(); glCtx.canvas = canvas;
  const otherGl = new G.WebGL2RenderingContext(); otherGl.canvas = other;
  function dispatch(type, target) { (listeners[type] || []).forEach(f => f({ type, target, preventDefault() {} })); (target._on && target._on[type] || []).forEach(f => f({ type, target, preventDefault() {} })); }
  canvas._on = {};
  canvas.addEventListener = (k, f) => { (canvas._on[k] = canvas._on[k] || []).push(f); };
  function run(ms) {
    const end = t + ms;
    for (;;) {
      timers.sort((a, b) => a.at - b.at || a.id - b.id);
      const n = timers[0];
      if (!n || n.at > end) break;
      t = n.at;
      if (n.every) n.at += n.every; else timers.shift();
      n.f();
    }
    t = end;
  }
  function overlay() { const b = all(html, c => c.attrs['data-blk2'] === '1', []); return b.length ? b[0] : null; }
  function overlayText() { const o = overlay(); return o ? o.textContent : ''; }
  function button(label) { const o = overlay(); if (!o) return null; return all(o, c => c.tagName === 'BUTTON' && c.textContent === label, [])[0] || null; }
  return { G, ctx, trace, lines, run, dispatch, canvas, gpuCtx, glCtx, otherGl, overlay, overlayText, button, reloads, document, all, html };
}

// ---------- engine model ----------
// wrapFrameCallback: the JSBody text from WebMain93.java lines 541-556, verbatim.
const WRAP = 'var traps = 0;var run = function() {  try {    fn();    traps = 0;  } catch (err) {    traps++;' +
  "    console.error('[26.3-web] frame trap (' + traps + '/5):', err);    if (onTrap) { try { onTrap(); } catch (e2) {} }" +
  '    if (traps <= 5) {      window.requestAnimationFrame(run);    } else {' +
  "      console.error('[26.3-web] FRAME LOOP STOPPED after ' + traps + ' consecutive JS/WASM traps; reload to recover.');    }  }};return run;";
// jsReloadError: WebMods93.java lines 10820-10846, verbatim body.
const RELOAD_ERROR = "var box = document.createElement('div');box.setAttribute('role', 'alert');" +
  "box.style.cssText = 'position:fixed;inset:0;z-index:2147483647;background:#151515ed;color:white;padding:15vh 15vw;font:18px/1.5 sans-serif';" +
  "box.textContent = message;var button = document.createElement('button');button.textContent = 'Retry save and reload';" +
  "button.style.cssText = 'display:block;margin-top:1em;padding:0.6em 1em;font:inherit';" +
  "button.onclick = function() { box.parentNode.removeChild(box); retry(); };box.appendChild(button);" +
  "if (backup) { var copy = document.createElement('button'); copy.textContent = 'Download available world data (may be incomplete)'; copy.style.cssText = button.style.cssText; copy.onclick = function() { backup(); }; box.appendChild(copy); }" +
  "var host = document.fullscreenElement;if (host && host.tagName === 'CANVAS') { if (document.exitFullscreen) { document.exitFullscreen(); } host = null; }" +
  "(host || document.body || document.documentElement).appendChild(box);if (document.exitPointerLock) { document.exitPointerLock(); }button.focus();";

function engine(W, opt) {
  const G = W.G;
  const E = { reloading: false, glLost: false, frames: 0, failNext: 0, gpu: opt.gpu, deviceLost: false, holdReload: opt.holdReload, reloadDone: false };
  const wrapFC = vm.runInContext('(function(fn,onTrap){' + WRAP + '})', W.ctx);
  const reloadError = vm.runInContext('(function(message,retry,backup){' + RELOAD_ERROR + '})', W.ctx);
  E.println = s => G.console.log(s);  // TeaVM System.out -> console (as in the page)
  function reloadForGpuRecovery(fail) {
    E.reloading = true;
    if (fail) { const status = 'Reload paused. Keep this tab open. ' + fail; E.println('[26.3-web] ' + status); reloadError(status, () => {}, null); return; }
    if (!E.holdReload) G.setTimeout(() => { E.reloadDone = true; G.location.reload(); }, 300); // prepareForReload -> jsReloadPage
    // held: prepareForReload never calls back, nothing else happens (BLK1 cause 2)
  }
  E.reloadWithWebGl = (why, fail) => { E.println('[26.3-web] graphics: WebGPU failed after start (' + why + '); reloading with WebGL2'); reloadForGpuRecovery(fail); };
  function pumpFrame() {
    if (E.reloading) return;
    if (E.glLost) { G.setTimeout(guarded, 50); return; }
    if (E.failNext > 0) { E.failNext--; throw new Error('wasm trap: unreachable'); }
    if (E.gpu) { const tx = W.gpuCtx.getCurrentTexture(); W.trace.push('engine got ' + (tx && tx.tex)); } else W.trace.push('engine got ' + W.glCtx.clear(16640));
    W.otherGl.clear(16384); // another canvas keeps drawing: must not count as the game drawing
    if (E.gpu && E.deviceLost) { E.reloadWithWebGl('device lost: unknown', opt.failDetail); return; }
    E.frames++;
    G.requestAnimationFrame(guarded);
  }
  const guarded = wrapFC(pumpFrame, () => {});
  // another canvas (panorama/UI) keeps drawing on its own timer the whole time: it must never count as the game drawing
  const side = () => { W.otherGl.clear(16384); G.setTimeout(side, 100); };
  E.start = () => { G.requestAnimationFrame(guarded); side(); };
  E.loseContext = () => { E.glLost = true; W.dispatch('webglcontextlost', W.canvas); G.console.warn('[26.3-web] WebGL2 context lost (background tab / GPU reset); awaiting restore'); };
  E.restoreContext = reload => { E.glLost = false; W.dispatch('webglcontextrestored', W.canvas); if (reload) reloadForGpuRecovery(null); };
  return E;
}

// ---------- scenarios ----------
// each returns a list of [checkpoint name, overlay text or '' , extra] and leaves W.trace for comparison.
const SCEN = {
  traps_stop(W) { const E = engine(W, { gpu: true }); E.start(); W.run(1000); const c = [['before', W.overlayText()]];
    E.failNext = 6; W.run(1000); c.push(['after 6 traps', W.overlayText(), !!W.button('Reload'), !!W.button('Save its log')]);
    W.run(30000); c.push(['30 s later', W.overlayText()]); const b = W.button('Reload'); b && b.click(); c.push(['reload pressed', W.reloads.length]); return c; },
  traps_recover(W) { const E = engine(W, { gpu: true }); E.start(); W.run(500); E.failNext = 3; W.run(2000); return [['3 traps then frames', W.overlayText()]]; },
  java_stop(W) { const E = engine(W, { gpu: false }); E.start(); W.run(500);
    W.G.console.error('[26.3-web] FRAME LOOP STOPPED \u2014 the client is no longer rendering. 30 failures in 10s, after 1200 presented frames and 1300 attempts. The canvas is frozen from here; reload to recover.');
    E.reloading = true; /* model: pumpFrame returns without scheduling (same effect as the engine's return) */ W.run(5000); return [['java stop', W.overlayText(), !!W.button('Reload')]]; },
  gpu_lost_held(W) { const E = engine(W, { gpu: true, holdReload: true }); E.start(); W.run(1000); E.deviceLost = true; W.run(1000);
    const c = [['1 s after device loss', W.overlayText(), !!W.button('Reload')]]; W.run(16000); c.push(['17 s, still held', W.overlayText(), !!W.button('Reload')]); c.push(['auto reloads', W.reloads.length]); return c; },
  gpu_lost_reloads(W) { const E = engine(W, { gpu: true, holdReload: false }); E.start(); W.run(1000); E.deviceLost = true; W.run(1000); return [['device loss, normal reload', W.overlayText(), W.reloads.length]]; },
  gpu_lost_paused(W) { const E = engine(W, { gpu: true, failDetail: 'Saving is taking longer than expected. Wait a moment, then retry.' }); E.start(); W.run(1000); E.deviceLost = true; W.run(1000);
    const eng = W.all(W.html, c => c.attrs.role === 'alert', []).length; return [['paused, engine box', W.overlayText(), eng]]; },
  paused_no_box(W) { const E = engine(W, { gpu: true }); E.start(); W.run(500); E.reloading = true; E.println('[26.3-web] Reload paused. Keep this tab open. Could not stop the world. x'); W.run(2000);
    return [['paused line, no engine box', W.overlayText()]]; },
  ctx_lost_restored(W) { const E = engine(W, { gpu: false }); E.start(); W.run(1000); W.document.hidden = true; E.loseContext(); W.run(3000);
    const c = [['lost', W.overlayText()]]; W.document.hidden = false; E.restoreContext(false); W.run(2000); c.push(['restored, frames again', W.overlayText()]); return c; },
  ctx_lost_reload_held(W) { const E = engine(W, { gpu: false, holdReload: true }); E.start(); W.run(1000); E.loseContext(); W.run(1000);
    const c = [['lost', W.overlayText()]]; E.restoreContext(true); W.run(1000); c.push(['restored, reloading', W.overlayText()]); W.run(16000); c.push(['17 s, held', W.overlayText(), !!W.button('Reload')]); return c; },
  ctx_lost_long(W) { const E = engine(W, { gpu: false }); E.start(); W.run(1000); E.loseContext(); W.run(21000); return [['lost 21 s visible', W.overlayText(), !!W.button('Reload')]]; },
  normal(W) { const E = engine(W, { gpu: true }); E.start(); W.run(10000); W.G.console.log('[26.3-web] frame 600 screen=TitleScreen overlay=-'); W.run(1000); return [['normal play', W.overlayText()]]; },
};

// expectations on the with-790 run
const EXPECT = {
  traps_stop: c => /Graphics stopped/.test(c[1][1]) && c[1][2] && c[1][3] === false && /Graphics stopped/.test(c[2][1]) && c[3][1] === 1 && c[0][1] === '',
  traps_recover: c => c[0][1] === '',
  java_stop: c => /Graphics stopped/.test(c[0][1]) && c[0][2],
  gpu_lost_held: c => /Graphics failed, reloading/.test(c[0][1]) && !c[0][2] && /reload has not started/.test(c[1][1]) && c[1][2] && c[2][1] === 0,
  gpu_lost_reloads: c => /Graphics failed, reloading/.test(c[0][1]) && c[0][2] === 1,
  gpu_lost_paused: c => c[0][1] === '' && c[0][2] === 1,
  paused_no_box: c => /Reload paused/.test(c[0][1]) && /Could not stop the world/.test(c[0][1]),
  ctx_lost_restored: c => /Graphics paused by Chrome/.test(c[0][1]) && c[1][1] === '',
  ctx_lost_reload_held: c => /Graphics paused by Chrome/.test(c[0][1]) && /Reloading graphics/.test(c[1][1]) && /reload has not started/.test(c[2][1]) && c[2][2],
  ctx_lost_long: c => /Graphics paused by Chrome/.test(c[0][1]) && c[0][2],
  normal: c => c[0][1] === '',
};

function runAll(code, label, quiet) {
  let fail = 0;
  for (const name of Object.keys(SCEN)) {
    const A = makeWorld(null), Bw = makeWorld(code);
    let ca, cb, err = '';
    try { ca = SCEN[name](A); cb = SCEN[name](Bw); } catch (e) { err = String(e && e.stack || e).split('\n')[0]; }
    // the reload pressed by the harness in traps_stop is a person's click; compare traces up to that click
    const cut = tr => { const i = tr.indexOf('location.reload'); return name === 'traps_stop' && i >= 0 ? tr.slice(0, i) : tr; };
    const same = !err && JSON.stringify(cut(A.trace)) === JSON.stringify(cut(Bw.trace));
    const ok = !err && same && EXPECT[name](cb);
    if (!ok) fail++;
    if (!quiet) say((ok ? 'ok   ' : 'FAIL ') + name + ' | engine trace same: ' + same + ' (' + A.trace.length + ' events) | ' +
      (err || JSON.stringify(cb.map(x => x.map(v => typeof v === 'string' ? v.replace(/\s+/g, ' ').slice(0, 70) : v)))));
  }
  say(label + ': ' + (Object.keys(SCEN).length - fail) + ' pass, ' + fail + ' fail');
  return fail;
}

let total = runAll(CODE, 'shipped');
if (MUT) {
  const M = [
    ['drops getCurrentTexture return', 'return o.apply(this,arguments)};w.__blk2=1', 'o.apply(this,arguments)};w.__blk2=1'],
    ['counts every canvas', 'return!!c&&c.id==="game_frame"', 'return!!c'],
    ['no STOPPED message', 'if(s.indexOf("FRAME LOOP STOPPED")>=0)set("stopped");', 'if(0);'],
    ['reloads by itself after 15 s', 'B.hint=!0;render()}', 'B.hint=!0;render();G.location.reload()}'],
    ['never hides', 'if(B.draws-B.base>=5)return clear();', ''],
    ['swallows console lines', '"string"==typeof a&&a.length<4e3&&line(a);return o.apply(con,arguments)', '"string"==typeof a&&a.length<4e3&&line(a);if(RX.test(a))return;return o.apply(con,arguments)'],
    ['duplicates the engine box', 'function engineBox(){', 'function engineBox(){return!1;'],
    ['no hint for a held reload', '(B.state==="gpu"||B.state==="glreload")&&age>15e3', '!1'],
    ['adds a frame request', 'B.iv||(B.iv=setInterval(tick,500))', 'B.iv||(B.iv=setInterval(tick,500));G.requestAnimationFrame(function(){})'],
  ];
  let caught = 0;
  for (const [n, a, b] of M) {
    if (CODE.split(a).length !== 2) { say('mutant ' + n + ': anchor not found exactly once (harness bug)'); total++; continue; }
    const f = runAll(CODE.replace(a, b), 'mutant ' + n, true);
    if (f > 0) caught++; else total++;
    say('mutant ' + n + ': ' + (f > 0 ? 'CAUGHT (' + f + ' failed)' : 'NOT CAUGHT'));
  }
  say('mutants caught ' + caught + ' of ' + M.length);
}
say('RESULT ' + (total ? 'FAIL' : 'PASS'));
fs.writeFileSync(outFile, out.join('\n') + '\n');
