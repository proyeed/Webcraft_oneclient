// Offline checks for recipe 290. Usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_s11.js [code-file]
// code-file defaults to tools\s11.js; pass an extracted built slot4 piece to test the built copy.
const fs = require('fs'), vm = require('vm'), path = require('path');
const file = process.argv[2] || path.join(__dirname, 's11.js');
let code = fs.readFileSync(file, 'utf8');
if (code.includes('function W(e){var t;')) { const i = code.indexOf('var __s11='); code = code.slice(i, code.indexOf('function W(e){var t;', i)); }
let fails = 0, passes = 0; const ok = (c, m) => { c ? passes++ : (fails++, console.log('FAIL', m)); };
let now = 0, logs = [];
function el(tag) { return { tag, childNodes: [], style: {}, attrs: {}, textContent: '', innerHTML: '', parentNode: null,
  appendChild(c) { c.parentNode = this; this.childNodes.push(c); return c; }, setAttribute(k, v) { this.attrs[k] = v; } }; }
const body = el('body');
const ctx = { performance: { now: () => now }, console: { info: m => logs.push(m) }, setInterval: () => 1, clearInterval() {},
  requestAnimationFrame() {}, window: {}, Math, JSON, String, Object, Array, Infinity,
  document: { hidden: false, head: el('head'), documentElement: el('html'), createElement: el } };
// textContent="" on the note box must drop children, as in a browser
const box = el('div'); Object.defineProperty(box, 'textContent', { set(v) { this.childNodes.forEach(c => c.parentNode = null); this.childNodes = []; }, get() { return ''; } });
ctx.__s10N = { compile: 'Compiling mods', start: 'Starting Minecraft', pass1: 'Loading resources, pass 1', menu: 'Building the menu', pass2: 'Loading resources, pass 2', finish: 'Opening the title screen' };
ctx.__s10 = { steps: ['compile', 'start', 'pass1', 'menu', 'pass2', 'finish'], step: 0, ms: {}, done: false, shown: null };
ctx.__s10fmt = s => { s = Math.max(0, Math.round(s)); const m = Math.floor(s / 60), x = s % 60; return m + ':' + (x < 10 ? '0' : '') + x; };
vm.createContext(ctx); vm.runInContext(code, ctx);

// 1. wheel plan: simulate the CSS animation of every digit place and compare with the expected clock text
function shown(plan, t, down) {
  let s = '';
  plan.forEach((x, i) => {
    if (plan.length - 2 === i) s += ':';
    const el = x.o + t; let idx;
    if (down && el >= x.cnt * x.per) idx = x.n; else idx = Math.floor((el % x.per) / (x.per / x.n));
    s += x.c[idx];
  });
  return s;
}
const fmt = (v, md) => { v = Math.max(0, Math.floor(v)); const m = Math.floor(v / 60), x = v % 60; return (md === 2 && m < 10 ? '0' : '') + m + ':' + (x < 10 ? '0' : '') + x; };
let n1 = 0;
for (const V of [0, 0.4, 3.2, 9.5, 59.7, 60, 61.2, 125.49, 599.6, 600.2, 754.3, 1220.8, 2999.9]) {
  const plan = ctx.__s11plan(V, true), md = plan.length === 4 ? 2 : 1;
  for (let t = 0; t <= V + 40; t += 0.37) {
    const r = V + 0.5 - t; if (Math.abs(r - Math.round(r)) < 1e-6) continue; const want = fmt(Math.max(0, r), md), got = shown(plan, t, true); n1++;
    ok(got === want, `down V=${V} t=${t.toFixed(2)} got ${got} want ${want}`);
    if (got !== want) break;
  }
}
for (const E of [0, 7.3, 59.9, 312.4, 650]) {
  const plan = ctx.__s11plan(E, false), md = plan.length === 4 ? 2 : 1;
  for (let t = 0; t < 280; t += 0.41) {
    if (Math.abs(E + t - Math.round(E + t)) < 1e-6) continue; const want = fmt(E + t, md), got = shown(plan, t, false); n1++;
    ok(got === want, `up E=${E} t=${t.toFixed(2)} got ${got} want ${want}`); if (got !== want) break;
  }
}
console.log('clock wheel samples', n1);

// 2. stall logger: lines, step names, summary
const S10 = ctx.__s10;
for (let i = 0; i < 300; i++) { now = 1000 + i * 100; ctx.__s11h('line ' + i); }
S10.step = 3; S10.ms = { compile: 30000, start: 20000, pass1: 40000 };
now = 200000; ctx.__s11stall(5000, 3000, 'long task');
ok(/stall 3000 ms at 5.0 s \(long task\), step: Compiling mods; Console lines during it: 31, first: "line 40", last: "line 70"; line before it: "line 39"/.test(logs[0]), 'stall line 1: ' + logs[0]);
ctx.__s11stall(95000, 103000, 'long task'); ok(/step: Building the menu/.test(logs[1]), 'menu step: ' + logs[1]);
ctx.__s11stall(60000, 150, 'long task'); ok(logs.length === 2, '<200 ms not logged');
ctx.__s11h('[S11] x'); ok(ctx.__s11.ri === 300, '[S11] lines not kept');
S10.done = true; S10.step = 5; S10.ms = { compile: 30000, start: 20000, pass1: 40000, menu: 100000, pass2: 70000, finish: 30000 };
ctx.__s11stall(250000, 900, 'long task'); ok(/step: Loading resources, pass 2/.test(logs[2]), 'pass2 step: ' + logs[2]);
now = 300000; ctx.__s11sum('at the lobby');
ok(/stall summary at the lobby \(5:00 after page open, frame gap\): 3 stall\(s\) over 200 ms, 106.9 s stalled in all \(36% of the time\); top 5: 1\) 103.0 s at 95.0 s \(Building the menu\), 2\) 3.0 s at 5.0 s \(Compiling mods\), 3\) 0.9 s at 250.0 s \(Loading resources, pass 2\)/.test(logs[3]), 'summary: ' + logs[3]);
ctx.__s11stall(310000, 5000, 'x'); ok(logs.length === 4, 'nothing after summary');

// 3. note box painting: countdown split, estimating elapsed clock, plain text, no rebuild while on time
now = 10000; S10.shown = 251.2;
ctx.__s11paint(box, 'Loading resources, pass 1\nStart-up: about 4:11 left \u00b7 now: Loading resources, pass 1');
const c = ctx.__s11.ck;
ok(box.childNodes.length === 3 && c.a.textContent === 'Loading resources, pass 1\nStart-up: about ' && c.b.textContent === ' left \u00b7 now: Loading resources, pass 1', 'countdown split: ' + JSON.stringify([c.a.textContent, c.b.textContent]));
ok(/s11k10 10s steps\(10,end\)/.test(c.w.innerHTML) && /s11k6 60s/.test(c.w.innerHTML) && c.w.style.display === '', 'wheel html');
const h1 = c.w.innerHTML; now = 11000; S10.shown = 250.3; ctx.__s11paint(box, 'x\nStart-up: about 4:10 left \u00b7 now: y');
ok(c.w.innerHTML === h1, 'no rebuild when the running wheel is on time');
now = 12000; S10.shown = 230; ctx.__s11paint(box, 'x\nStart-up: about 3:50 left \u00b7 now: y'); ok(c.w.innerHTML !== h1, 'rebuild on a jump');
ctx.__s11paint(box, 'Start-up: estimating time left\u2026 \u00b7 now: Compiling mods');
ok(c.a.textContent.endsWith('Compiling mods \u00b7 ') && c.b.textContent === ' since page open' && !/ 1 forwards/.test(c.w.innerHTML) && /infinite/.test(c.w.innerHTML), 'elapsed clock');
ctx.__s11paint(box, 'Start-up: almost done \u00b7 now: z'); ok(c.w.style.display === 'none' && c.a.textContent === 'Start-up: almost done \u00b7 now: z', 'plain text hides clock');
ok(box.attrs['aria-label'] === 'Start-up: almost done \u00b7 now: z' && c.w.attrs['aria-hidden'] === 'true', 'screen reader text');
console.log(fails ? `FAILED ${fails} (passed ${passes})` : `ALL PASS (${passes} checks)`);
process.exitCode = fails ? 1 : 0;
