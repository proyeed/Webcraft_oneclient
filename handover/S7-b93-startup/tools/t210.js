// Replays a real Console log (chk1, b90-4: first start + F5) through recipe 210's functions, cut from the built slot4,
// with a fake page (C.bootStage, document, timers, performance.now = the log's own time). Prints every stage/note change.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t210.js <slot4 js> <console log>
const fs = require('fs');
const src = fs.readFileSync(process.argv[2], 'utf8');
const a = src.indexOf('var __s7s='), b = src.indexOf('function W(e){var t;');
if (a < 0 || b < a) throw new Error('recipe 210 functions not found in slot4');
const funcs = src.slice(a, b);
let now = 0; const out = []; let titleSeen = false; let firstFrame = false; let pageT0 = 0;
const timers = [];
const C = { bootStage: (t) => out.push([now, 'stage', t]), get titleSeen() { return titleSeen; } };
const el = { style: {}, hidden: false, setAttribute() {}, set textContent(v) { this._t = v; out.push([now, 'note', v]); }, get textContent() { return this._t; } };
const document = { body: { appendChild() {} }, createElement: () => el };
const performance = { now: () => (now - pageT0) * 1000 };
const setTimeout = (f, ms) => { timers.push([now + ms / 1000, f]); return timers.length; };
const clearTimeout = (i) => { if (timers[i - 1]) timers[i - 1][1] = null; };
const run = new Function('C', 'document', 'performance', 'setTimeout', 'clearTimeout', funcs + ';return __s7;');
let s7 = run(C, document, performance, setTimeout, clearTimeout);
const origHidden = Object.getOwnPropertyDescriptor(el, 'hidden');
for (const line of fs.readFileSync(process.argv[3], 'utf8').split(/\r?\n/)) {
  const m = /^\s*(\d+\.\d)\s+(\S+)\s(.*)$/.exec(line); if (!m) continue;
  now = +m[1]; const msg = m[3];
  for (const t of timers) if (t[1] && t[0] <= now) { const f = t[1]; t[1] = null; f(); if (el.hidden) out.push([t[0], 'note', '(hidden)']); }
  if (m[2] === 'navigated') { // a new page: fresh state, as after F5
    pageT0 = now; titleSeen = false; firstFrame = false; timers.length = 0;
    s7 = run(C, document, performance, setTimeout, clearTimeout); out.push([now, 'page', msg]); continue;
  }
  if (/^(log|info)$/.test(m[2])) s7(msg);
  if (msg.indexOf('MILESTONE 4: first client frame') >= 0) firstFrame = true;
  if (firstFrame && !titleSeen && /\[26\.3-web\] frame \d+ screen=\S+ overlay=- /.test(msg)) titleSeen = true;
}
for (const [t, k, v] of out) console.log(t.toFixed(1).padStart(7), k.padEnd(5), String(v).slice(0, 230));
