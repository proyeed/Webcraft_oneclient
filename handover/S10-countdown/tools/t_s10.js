// Offline test of recipe 215's countdown. Replays real 140-jar Console logs (CHK-b90-4 chk1, CHK-b90-5 chk5: first start + F5)
// through the estimator code, with a fake page: performance.now = the log's own time since `navigated` x speed scale,
// localStorage kept per simulated device across pages, 1 s ticks.
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_s10.js <s10.js | built slot4> [out.txt]
const fs = require('fs');
let src = fs.readFileSync(process.argv[2], 'utf8');
{ const a = src.indexOf('var __s10={'), m = 'try{__s10init()}catch(e){}', b = src.indexOf(m);
  if (a < 0 || b < a) throw new Error('recipe 215 code not found'); src = src.slice(a, b + m.length); }
const H = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\';
function pages(f) { const out = []; let cur = null;
  for (const line of fs.readFileSync(f, 'utf8').split(/\r?\n/)) {
    const m = /^\s*(\d+\.\d)\s+(\S+)\s(.*)$/.exec(line); if (!m) continue;
    if (m[2] === 'navigated') { cur = { t0: +m[1], ev: [] }; out.push(cur); continue; }
    if (cur && /^(log|info)$/.test(m[2])) cur.ev.push([+m[1] - cur.t0, m[3]]);
  } return out; }
const P = /screen=(GenericMessageScreen|ConnectScreen|LevelLoadingScreen|ReceivingLevelScreen|ProgressScreen)|overlay=LoadingOverlay/, Z = / screen=TitleScreen overlay=- /;
function titleT(ev) { let ff = false; for (const [t, e] of ev) { if (e.indexOf('MILESTONE 4: first client frame') >= 0) ff = true;
  if (e.indexOf('[26.3-web] frame ') >= 0 && e.indexOf(' screen=') >= 0 && (Z.test(e) || !P.test(e) && / screen=(?!-[ ]|WebModErrorsScreen[ ])\S+ overlay=- /.test(e))) return t; } return null; }
function truthEnd(ev, p2) { const tt = titleT(ev); if (!p2) return tt; let n = 0;
  for (const [t, e] of ev) { if (e.indexOf('Resource reload finished') >= 0) n++; if (n >= 2 && e.indexOf('[26.3-web] frame ') >= 0 && e.indexOf(' overlay=- ') >= 0) return t; } return null; }
function noPass2(ev) { const tt = titleT(ev); return ev.filter(x => x[0] <= tt + 0.5 || x[1].indexOf('[26.3-web] frame') >= 0 && x[0] < tt + 40).filter(x => x[1].indexOf('Reloading ResourceManager') < 0 || x[0] < tt); }
function makeLS() { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), _m: m }; }
function run(ev, scale, ls, key, p2truth) {
  let now = 0, titleSeen = false; const intervals = [], timeouts = [], notes = [];
  const C = { get titleSeen() { return titleSeen; } };
  const document = { querySelector: () => ({ content: key }) };
  const performance = { now: () => now * 1000 };
  const f = new Function('C', 'document', 'performance', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'localStorage', '__s7note',
    src + ';return {S:__s10,h:__s10h};');
  const env = f(C, document, performance, (fn, ms) => timeouts.push([now + ms / 1000, fn]), () => {}, (fn) => { intervals.push(fn); return intervals.length; },
    (i) => { intervals[i - 1] = null; }, ls, (t) => notes.push([now, t]));
  const blk = [0, 0]; for (const [t, e] of ev) { const m = /client mixin timing: setup=(\d+)ms.*apply=(\d+)ms/.exec(e); if (m) { blk[0] = (t - (+m[1] + +m[2]) / 1000) * scale; blk[1] = t * scale; break; } }
  const S = env.S, tt = titleT(ev) * scale, end = truthEnd(ev, p2truth) * scale, rows = []; let i = 0, last = null;
  for (let tick = 1; tick < end + 120; tick++) {
    while (i < ev.length && ev[i][0] * scale <= tick) { now = ev[i][0] * scale; if (now >= tt) titleSeen = true; env.h(ev[i][1]); i++; }
    now = tick; if (now >= tt) titleSeen = true;
    if (!(tick > blk[0] && tick < blk[1])) for (const fn of intervals) fn && fn(); // no timer runs during the synchronous weave
    rows.push([tick, S.line, Math.max(0, end - tick), S.shown, S.steps && S.steps[S.step]]);
    if (S.done && !last) last = tick;
    if (S.done && tick > (last || 0) + 2) break;
  }
  return { rows, end, doneAt: last, S };
}
const out = []; const say = s => out.push(s);
function report(name, r) {
  const { rows, end } = r; let firstNum = null, maxUp = 0, neg = false, errs = [], prev = null;
  for (const [t, line, truth, shown] of rows) {
    if (/about \d/.test(line) && firstNum == null) firstNum = t;
    if (shown != null && prev != null && shown - prev > maxUp) maxUp = shown - prev; if (shown != null) prev = shown;
    if (/-\d/.test(line)) neg = true;
    if (shown != null && t >= end * 0.25 && t < end) errs.push(Math.abs(shown - truth) / Math.max(30, truth));
  }
  const at = q => { const t = Math.round(end * q), r0 = rows.find(x => x[0] === t); return r0 ? `${q * 100}%: shown "${(r0[1] || '').replace('Start-up: ', '')}" true ${fmt(r0[2])}` : ''; };
  say(`## ${name}`);
  say(`true start ${fmt(end)} (${end.toFixed(0)} s); countdown ends at ${r.doneAt} s ("${(rows.find(x => x[0] === r.doneAt) || [])[1]}")`);
  say(`first number at ${firstNum} s; biggest rise between two ticks ${maxUp.toFixed(1)} s; negative shown: ${neg}; ` +
    `median error after 25%: ${(median(errs) * 100).toFixed(0)}%, worst ${(Math.max(...errs, 0) * 100).toFixed(0)}% (error / max(30 s, true left))`);
  for (const q of [0.05, 0.1, 0.25, 0.5, 0.75, 0.9, 0.98]) say('  ' + at(q));
  r.err = median(errs); r.worst = Math.max(...errs, 0); r.maxUp = maxUp; r.neg = neg; return r;
}
function median(a) { if (!a.length) return 0; const b = a.slice().sort((x, y) => x - y); return b[b.length >> 1]; }
function fmt(s) { s = Math.round(s); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
const c1 = pages(H + 'CHK-b90-4\\logs\\chk1.console.log'), c5 = pages(H + 'CHK-b90-5\\logs\\chk5.console.log');
const res = [];
for (const [dev, sc] of [['fast PC (x1)', 1], ['Chromebook (x4)', 4]]) {
  // 1) b90 behaviour: options.txt never saved (pre-102), pass 2 on every start. Two builds in a row.
  res.push(report(`${dev}, chk5 first start, empty device (shape from chk1, speed measured here)`, run(c5[0].ev, sc, makeLS(), 'Z', true)));
  let ls = makeLS();
  res.push(report(`${dev}, build A first start, empty device (circular: the shape is this same log)`, run(c1[0].ev, sc, ls, 'A', true)));
  res.push(report(`${dev}, build A after F5`, run(c1[1].ev, sc, ls, 'A', true)));
  res.push(report(`${dev}, build A second F5 (warm history now exists; replays chk5's F5)`, run(c5[1].ev, sc, ls, 'A', true)));
  res.push(report(`${dev}, new build B first start (cold, history from A)`, run(c5[0].ev, sc, ls, 'B', true)));
  res.push(report(`${dev}, build B after F5`, run(c5[1].ev, sc, ls, 'B', true)));
  // 2) b93 behaviour with 102: options.txt saved with the mod packs after the first start, so F5 has no pass 2.
  ls = makeLS();
  res.push(report(`${dev}, b93-style first start (pass 2)`, run(c1[0].ev, sc, ls, 'K', true)));
  ls.setItem('mc:/options.txt', 'resourcePacks:["vanilla","file/__mcweb_mod_iris.zip"]');
  res.push(report(`${dev}, b93-style F5 (options saved, no pass 2)`, run(noPass2(c1[1].ev), sc, ls, 'K', false)));
  res.push(report(`${dev}, b93-style second F5 (warm no-pass-2 history; replays chk5's F5 without pass 2)`, run(noPass2(c5[1].ev), sc, ls, 'K', false)));
}
// 3) same device gets slower between starts (Chromebook on battery saver: x4, then x6)
{ const ls = makeLS(); run(c1[0].ev, 4, ls, 'A', true);
  res.push(report('Chromebook x4 first start, then F5 at x6 (device slower than its history)', run(c1[1].ev, 6, ls, 'A', true)));
  res.push(report('Chromebook x6 history, then F5 at x3 (device faster than its history)', (run(c1[0].ev, 6, makeLS(), 'A', true), run(c1[1].ev, 3, (() => { const l = makeLS(); run(c1[0].ev, 6, l, 'A', true); return l; })(), 'A', true)))); }
const ok = res.every(r => !r.neg && r.maxUp <= 3.01);
say(`\nSUMMARY: ${res.length} runs; no negative time: ${res.every(r => !r.neg)}; biggest rise per 1 s tick <= 3 s: ${res.every(r => r.maxUp <= 3.01)}; ` +
  `median error per run: ${res.map(r => (r.err * 100).toFixed(0) + '%').join(' ')}`);
say(ok ? 'ALL PASS (safety checks)' : 'FAIL');
const txt = out.join('\n'); console.log(txt); if (process.argv[3]) fs.writeFileSync(process.argv[3], txt);
