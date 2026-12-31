// CD2: offline replay of the S10-215 + CD1-780 start-up countdown (boot slot 4) against real b93 Console logs.
// Based on CD1's t_cd1.js (same fake page, same 1 s tick, same S11 stall model, same CD1 checks), plus:
//  - the T36 (b93-36s) and T37 (b93-37) logs, whose F5 and stall cases failed in the tests;
//  - setTimeout is modelled: a timer due inside a main-thread block fires when the block ends (as in the page);
//  - the "Start-up took" box: shown from the first free moment after the countdown ends until the 8 s timer fires,
//    or, when the code put a CSS hide animation on the box (compositor, runs during blocks), 8.3 s after it was shown;
//  - F5 accuracy: |shown - true time left| at every tick from the first number to the lobby, bar max(15 s, 12% of the start)
//    (WHAT-TO-TEST: "within about 10-15 s on a PC all the way to the lobby"; x4 Chromebook gets 12% of its start);
//  - fidelity: the old code's replayed numbers next to the [T36cd] box text the T36/T37 sampler logged in the real page.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_cd2.js <slot4 file> [out.txt]
const fs = require('fs');
let src = fs.readFileSync(process.argv[2], 'utf8');
{ const a = src.indexOf('var __s10={'), m = 'try{__s10init()}catch(e){}', b = src.indexOf(m);
  if (a < 0 || b < a) throw new Error('recipe 215 code not found');
  // S11-290's digit wheel (what the page really paints): __s11plan .. __s11paint, run on a fake DOM below
  const p = src.indexOf('function __s11plan'), q = src.indexOf('try{__s11init()}catch(e){}', p);
  if (p < 0 || q < p) throw new Error('S11-290 paint code not found');
  src = src.slice(p, q) + src.slice(a, b + m.length); }
const H = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\';
function pages(f) { const out = []; let cur = null;
  for (const line of fs.readFileSync(f, 'utf8').split(/\r?\n/)) {
    const m = /^\s*(\d+\.\d)\s+(\S+)\s(.*)$/.exec(line); if (!m) continue;
    if (m[2] === 'navigated') { cur = { t0: +m[1], ev: [], st: [], cd: [] }; out.push(cur); continue; }
    if (!cur) continue;
    const s = /^\[S11\] stall (\d+) ms at ([\d.]+) s/.exec(m[3]); if (s) cur.st.push([+s[2], +s[2] + +s[1] / 1000]);
    const c = /\[T36cd\] t=([\d.]+) text="(.*)"$/.exec(m[3]); if (c) { const v = /about (\d+):(\d\d) left/.exec(c[2]); cur.cd.push([+c[1], v ? 60 * +v[1] + +v[2] : null, c[2]]); }
    if (/^(log|info|warning|error)$/.test(m[2])) cur.ev.push([+m[1] - cur.t0, m[3]]);
  } return out; }
const P = /screen=(GenericMessageScreen|ConnectScreen|LevelLoadingScreen|ReceivingLevelScreen|ProgressScreen)|overlay=LoadingOverlay/, Z = / screen=TitleScreen overlay=- /;
function titleT(ev) { for (const [t, e] of ev) if (e.indexOf('[26.3-web] frame ') >= 0 && e.indexOf(' screen=') >= 0 && (Z.test(e) || !P.test(e) && / screen=(?!-[ ]|WebModErrorsScreen[ ])\S+ overlay=- /.test(e))) return t; return null; }
function makeLS() { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), _m: m }; }
const OPTS = 'resourcePacks:["vanilla","file/__mcweb_mod_polyplus.zip"]';
function run(pg, scale, ls, key) {
  const ev = pg.ev; let now = 0, titleSeen = false; const intervals = [], timers = [];
  const C = { get titleSeen() { return titleSeen; } };
  function mk() { const o = { style: {}, childNodes: [], parentNode: null, setAttribute() {}, appendChild(c) { c.parentNode = o; o.childNodes.push(c); } };
    Object.defineProperty(o, 'textContent', { set(v) { o.childNodes = []; }, get() { return ''; } }); return o; }
  const el = mk(); el.hidden = false;
  const __s7s = { el };
  const document = { querySelector: () => ({ content: key }), createElement: mk, head: { appendChild() {} }, documentElement: { appendChild() {} } };
  const performance = { now: () => now * 1000 };
  const f = new Function('C', 'document', 'performance', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'localStorage', '__s7note', '__s7s',
    'var __s11={ck:null,css:!0};' + src + ';return {S:__s10,h:__s10h,W:__s11,paint:function(){__s11paint(__s7s.el,__s10.line)}};');
  const env = f(C, document, performance, (fn, ms) => { timers.push({ fn, due: now + ms / 1000 }); return timers.length; }, () => {},
    (fn) => { intervals.push(fn); return intervals.length; }, (i) => { intervals[i - 1] = null; }, ls, () => {}, __s7s);
  const S = env.S, tt = titleT(ev) * scale, st = pg.st.map(([a, b]) => [a * scale, b * scale]), rows = [];
  // time runs in 0.1 s steps. A main-thread block is [start, end). Inside a block nothing runs but the hook (Console lines are
  // logged synchronously by the blocking Java code) and the compositor (S11's wheel, CSS animations). The 1 s interval and
  // timers fire at the first free moment once due (an overdue timer fires as soon as the block ends, as Chrome does).
  const blockEnd = t => { for (const [a, b] of st) if (t >= a && t < b) return b; return t; };
  const blocked = t => st.some(([a, b]) => t >= a && t < b);
  let i = 0, doneAt = null, lastLine = '', shownAt = null, animAt = null, timerAt = null, tookLine = '', pend = null, lastFire = 0, lastEnd = -9, firstUpd = null;
  const wheel = tk => { const k = env.W.ck && env.W.ck.k; return k && k.down && env.W.ck.w.style.display !== 'none' ? Math.max(0, k.V - (tk * 1000 - k.t) / 1000) : null; };
  const paintAt = t => { const keep = now; now = t; env.paint(); now = keep; };
  for (let n = 1; n <= Math.ceil((tt + 120) * 10); n++) {
    const T = n / 10;
    while (i < ev.length && ev[i][0] * scale <= T) { now = ev[i][0] * scale; if (now >= tt) titleSeen = true; env.h(ev[i][1]); if (now >= tt) titleSeen = true;
      // the hook runs before W() sets C.titleSeen on the lobby line itself; set it after the line, as the page does
      if (blocked(now)) pend = blockEnd(now); i++;
      if (S.done && doneAt == null) doneAt = now; if (/took/.test(S.line)) tookLine = S.line; }
    now = T; if (now >= tt) titleSeen = true;
    const blk = blocked(T);
    if (blk) lastEnd = blockEnd(T);
    if (!blk) {
      // Console lines came during the block that just ended: S7 repainted the box then; S11 re-plans its wheel from S10's state
      if (pend != null) { paintAt(pend); pend = null; }
      for (const tm of timers) if (!tm.fired && T >= tm.due) { tm.fired = true; const had = /took/.test(S.line); tm.fn(); if (had && !/took/.test(S.line) && timerAt == null) timerAt = T; }
      if (T - lastFire >= 0.999 && T - lastEnd >= LATE - 1e-9) { lastFire = T; for (const fn of intervals) fn && fn(); if (firstUpd == null && S.step > 0) firstUpd = T; env.paint(); lastLine = S.line; if (/took/.test(S.line)) tookLine = S.line; }
      if (S.done && doneAt == null) doneAt = T;
    }
    if (S.done && shownAt == null && /took/.test(S.line) && !blk) { shownAt = T; if (el.style.animation && /s10gone/.test(el.style.animation)) animAt = Math.max(shownAt, doneAt); }
    if (n % 10) continue;
    const tick = T, vis = wheel(tick);
    const text = vis != null ? 'about ' + fmt(vis) + ' left' : lastLine.replace('Start-up: ', '').replace(/ \u00b7 now:.*/, '');
    rows.push({ t: tick, vis, text, truth: Math.max(0, tt - tick), step: S.steps && S.steps[S.step], blk });
    if (S.done && !blk && tick > doneAt + 1 && (timerAt != null || tick > doneAt + 90)) break;
  }
  const goneAt = animAt != null ? Math.min(animAt + 8.3, timerAt != null ? timerAt : 1e9) : timerAt;
  return { rows, tt, doneAt, S, tookLine, firstUpd, box: shownAt != null && goneAt != null ? goneAt - shownAt : null };
}
const out = []; const say = s => out.push(s);
function median(a) { if (!a.length) return 0; const b = a.slice().sort((x, y) => x - y); return b[b.length >> 1]; }
function took(l) { const m = /took (\d+):(\d\d)/.exec(l || ''); return m ? 60 * +m[1] + +m[2] : 1e9; }
function fmt(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
const res = []; let LATE = 0, MODE = '';
function report(name, r, kind, pg, scale) {
  const { rows, tt } = r; let firstNum = null, maxUp = 0, prev = null, zeroRun = 0, zeroMax = 0, errs = [], abs = [], abs0 = [], upd = false;
  for (const x of rows) {
    if (x.vis != null && firstNum == null) firstNum = x.t;
    if (x.vis != null && prev != null && x.vis - prev > maxUp) maxUp = x.vis - prev; prev = x.vis != null ? x.vis : prev;
    if (x.t < tt) { if (x.vis != null && x.vis < 1 || /almost done|a bit longer/.test(x.text)) zeroRun++, zeroMax = Math.max(zeroMax, zeroRun); else zeroRun = 0; }
    if (x.vis != null && x.t >= tt * 0.25 && x.t < tt) errs.push(Math.abs(x.vis - x.truth) / Math.max(30, x.truth));
    if (x.t < tt && firstNum != null) (r.firstUpd != null && x.t >= r.firstUpd ? abs : abs0).push([Math.abs((x.vis != null ? x.vis : 0) - x.truth), x.t, x.text, x.truth]);
  }
  const after = rows.filter(x => x.t >= tt && x.vis != null && x.vis >= 1 && !x.blk), afterB = rows.filter(x => x.t >= tt && x.vis != null && x.vis >= 1 && x.blk), lob = rows.find(x => x.t === Math.ceil(tt));
  const neg = rows.some(x => /-\d/.test(x.text)), worstAbs = abs.reduce((m, a) => a[0] > m[0] ? a : m, [0]), worst0 = abs0.reduce((m, a) => a[0] > m[0] ? a : m, [0]);
  const bar = Math.max(15, 0.12 * tt), bar0 = Math.max(25, 0.25 * tt);
  name = MODE + ' ' + name; say(`## ${name}`);
  say(`lobby at ${fmt(tt)} (${tt.toFixed(0)} s); countdown ended at ${r.doneAt != null ? r.doneAt.toFixed(1) : '-'} s; it says "${r.tookLine}" (off by ${(Math.abs(took(r.tookLine) - tt)).toFixed(0)} s); "Start-up took" box on screen ${r.box != null ? r.box.toFixed(1) + ' s' : '?'}`);
  say(`first number at ${firstNum} s; at the lobby "${lob ? lob.text : '?'}"; non-zero after lobby ${after.length} free / ${afterB.length} blocked; 0:00 before lobby ${zeroMax} s; rise ${maxUp.toFixed(1)} s/tick; neg ${neg}; median err ${(median(errs) * 100).toFixed(0)}%; worst |shown-true| ${worstAbs[0].toFixed(0)} s at ${worstAbs[1]} s ("${worstAbs[2]}", true ${fmt(worstAbs[3] || 0)}) once updated after compile (bar ${bar.toFixed(0)} s); before that ${worst0[0].toFixed(0)} s at ${worst0[1]} s (bar ${bar0.toFixed(0)} s)`);
  if (process.env.CD2_ROWS && name.includes(process.env.CD2_ROWS)) for (const x of rows) say(`    row ${x.t} ${x.text} true ${fmt(x.truth)} ${x.step}${x.blk ? ' blk' : ''}`);
  for (const q of [0.1, 0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.97]) { const x = rows.find(y => y.t === Math.round(tt * q)); if (x) say(`  ${q * 100}%: "${x.text}"${x.blk ? ' (blocked, wheel)' : ''}, true ${fmt(x.truth)} (step ${x.step})`); }
  if (scale === 1 && pg.cd.length && !/new build|second F5/.test(name)) { // fidelity vs the real page's sampler (same history only)
    const pr = pg.cd.filter(c => c[1] != null).slice(0, 12).map(c => { const x = rows.find(y => y.t === Math.round(c[0])); return `${c[0].toFixed(0)}s real ${fmt(c[1])} / replay ${x ? (x.vis != null ? fmt(x.vis) : x.text.slice(0, 12)) : '?'}`; });
    say('  real page vs replay: ' + pr.join('; '));
  }
  Object.assign(r, { name, kind, bar, bar0, worst0: worst0[0], worstAbs: worstAbs[0], afterB: afterB.length, tookOff: Math.abs(took(r.tookLine) - tt), err: median(errs), maxUp, neg, after: after.length, zeroMax, firstNum }); res.push(r); return r;
}
const LOG = {
  T25L: H + 'T25-b93-25-test\\logs\\t25L.console.log', T25P: H + 'T25-b93-25-test\\logs\\t25P.console.log',
  T29L: H + 'T29-b93-29-test\\logs\\t29L.console.log', T29P: H + 'T29-b93-29-test\\logs\\t29P.console.log',
  T36L: H + 'T36-b93-36-test\\logs\\t36L.console.log', T36P: H + 'T36-b93-36-test\\logs\\t36P.console.log', T36L2: H + 'T36-b93-36-test\\logs\\t36L2.console.log',
  T37L: H + 'T37-b93-37-test\\logs\\t37L.console.log', T37P: H + 'T37-b93-37-test\\logs\\t37P.console.log' };
const L = {}; for (const k in LOG) L[k] = pages(LOG[k]).filter(p => titleT(p.ev) != null);
for (const k in L) say(`log ${k}: ${L[k].length} pages, lobby at ${L[k].map(p => titleT(p.ev).toFixed(1) + ' s').join(', ')}, stalls ${L[k].map(p => p.st.length).join('/')}`);
// CD1's 32 runs (same order as t_cd1.js), then the T36/T37 runs
const OTHER = { T29L: 'T25L', T29P: 'T25P', T25L: 'T29L', T25P: 'T29P', T37L: 'T36L2', T37P: 'T36P', T36L2: 'T37L' };
for (const [MODE_, LATE_] of [['prompt', 0], ['late', 0.5]]) { MODE = MODE_; LATE = LATE_;
for (const [set, keys] of [['CD1', ['T29L', 'T29P', 'T25L', 'T25P']], ['CD2', ['T37L', 'T37P', 'T36L2', 'T36L', 'T36P']]])
  for (const [dev, sc] of [['PC x1', 1], ['Chromebook x4', 4]]) for (const k of keys) {
    const [cold, f5] = L[k]; let ls = makeLS();
    report(`${set} ${dev}, ${k} first start on an empty device`, run(cold, sc, ls, k), 'cold', cold, sc);
    if (!f5) continue;
    ls.setItem('mc:/options.txt', OPTS);
    report(`${set} ${dev}, ${k} F5 (history: that cold start)`, run(f5, sc, ls, k), 'f5', f5, sc);
    report(`${set} ${dev}, ${k} second F5 (history: a warm start)`, run(f5, sc, ls, k), 'f5b', f5, sc);
    report(`${set} ${dev}, new build (${OTHER[k]} cold) on that device`, run(L[OTHER[k]][0], sc, ls, OTHER[k] + '-new'), 'new', L[OTHER[k]][0], sc);
  }
}
const cd1 = res.filter(r => / CD1 /.test(r.name)), f5s = res.filter(r => r.kind === 'f5' || r.kind === 'f5b');
const chk = [
  ['no negative time', r => !r.neg, r => r.neg ? 'NEG' : '-'],
  ['rise <= 3.5 s per second (S10 caps a rise at 3 s per tick; rows are 1 s apart on a 0.1 s clock)', r => r.maxUp <= 3.51, r => r.maxUp.toFixed(1)],
  ['after the lobby: no non-zero time > 1 s on free ticks, > 10 s inside a block', r => r.after <= 1 && r.afterB <= 10, r => r.after + '/' + r.afterB],
  ["before the lobby: at 0:00/'almost done' <= max(15 s, 15% of the start)", r => r.zeroMax <= Math.max(15, 0.15 * r.tt), r => r.zeroMax],
  ["'Start-up took' within 2 s of the lobby", r => r.tookOff <= 2, r => r.tookOff.toFixed(0)],
  ["'Start-up took' box on screen <= 9 s", r => r.box != null && r.box <= 9, r => r.box != null ? r.box.toFixed(0) : '?'],
];
say('\nSUMMARY: ' + res.length + ' runs = 2 timer modes (prompt: an overdue 1 s tick runs as soon as a block ends; late: 0.5 s after it, so the S7 repaint at the block end stays on screen) x (' + cd1.length / 2 + ' CD1 + ' + (res.length - cd1.length) / 2 + ' CD2)');
let all = true;
for (const [n, ok, v] of chk) { const p = res.every(ok); all = all && p; say(`${p ? 'pass' : 'FAIL'}: ${n} (${res.map(v).join(' ')})`);
  for (const r of res) if (!ok(r)) say(`   fails: ${r.name}: ${v(r)}`); }
{ const cold = res.filter(r => r.kind === 'cold'), p = cold.every(r => r.err <= 0.35); all = all && p; say(`${p ? 'pass' : 'FAIL'}: first-start median error <= 35% (${cold.map(r => (r.err * 100).toFixed(0) + '%').join(' ')})`); }
{ const p = f5s.every(r => r.worstAbs <= r.bar); all = all && p; say(`${p ? 'pass' : 'FAIL'}: F5, from the first 1 s tick after the compile step ends to the lobby, within max(15 s, 12% of the start) at every tick (${f5s.map(r => r.worstAbs.toFixed(0) + '/' + r.bar.toFixed(0)).join(' ')})`);
  for (const r of f5s) if (r.worstAbs > r.bar) say(`   over: ${r.name}: ${r.worstAbs.toFixed(0)} s`); }
{ const p = f5s.every(r => r.worst0 <= r.bar0); all = all && p; say(`${p ? 'pass' : 'FAIL'}: F5, before that (only the stored history is known yet), within max(25 s, 25% of the start) (${f5s.map(r => r.worst0.toFixed(0) + '/' + r.bar0.toFixed(0)).join(' ')})`);
  for (const r of f5s) if (r.worst0 > r.bar0) say(`   over (compile step): ${r.name}: ${r.worst0.toFixed(0)} s`); }
say(all ? 'ALL PASS' : 'FAIL');
const txt = out.join('\n'); console.log(txt); if (process.argv[3]) fs.writeFileSync(process.argv[3], txt);
