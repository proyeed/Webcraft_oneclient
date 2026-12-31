// CD1: offline replay of the S10-215 start-up countdown against real b93 Console logs (T25, T29: cold first start + F5 each).
// Fake page: performance.now = log time since `navigated` x scale; one localStorage per simulated device; 1 s ticks.
// The tick does NOT run inside a main-thread block: every `[S11] stall N ms at T s` line of that page (weave, pass 1, ...)
// blocks it, as in the real page. During a block the S11-290 CSS wheel keeps counting the last shown value down to 0:00.
// "truth" = the lobby (first `[26.3-web] frame ... screen=<not a loading screen> overlay=- ` line, what sets C.titleSeen).
// usage: KiroCrew.exe (ELECTRON_RUN_AS_NODE=1) t_cd1.js <file holding the s10 code: built slot4 or patched> [out.txt]
const fs = require('fs');
let src = fs.readFileSync(process.argv[2], 'utf8');
{ const a = src.indexOf('var __s10={'), m = 'try{__s10init()}catch(e){}', b = src.indexOf(m);
  if (a < 0 || b < a) throw new Error('recipe 215 code not found'); src = src.slice(a, b + m.length); }
const H = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\';
function pages(f) { const out = []; let cur = null;
  for (const line of fs.readFileSync(f, 'utf8').split(/\r?\n/)) {
    const m = /^\s*(\d+\.\d)\s+(\S+)\s(.*)$/.exec(line); if (!m) continue;
    if (m[2] === 'navigated') { cur = { t0: +m[1], ev: [], st: [] }; out.push(cur); continue; }
    if (!cur) continue;
    const s = /^\[S11\] stall (\d+) ms at ([\d.]+) s/.exec(m[3]); if (s) cur.st.push([+s[2], +s[2] + +s[1] / 1000]);
    if (/^(log|info|warning|error)$/.test(m[2])) cur.ev.push([+m[1] - cur.t0, m[3]]);
  } return out; }
const P = /screen=(GenericMessageScreen|ConnectScreen|LevelLoadingScreen|ReceivingLevelScreen|ProgressScreen)|overlay=LoadingOverlay/, Z = / screen=TitleScreen overlay=- /;
function titleT(ev) { for (const [t, e] of ev) if (e.indexOf('[26.3-web] frame ') >= 0 && e.indexOf(' screen=') >= 0 && (Z.test(e) || !P.test(e) && / screen=(?!-[ ]|WebModErrorsScreen[ ])\S+ overlay=- /.test(e))) return t; return null; }
function makeLS() { const m = new Map(); return { getItem: k => m.has(k) ? m.get(k) : null, setItem: (k, v) => m.set(k, String(v)), _m: m }; }
const OPTS = 'resourcePacks:["vanilla","file/__mcweb_mod_polyplus.zip"]'; // what the real page has saved after its first start (F5 logs: 251 lines)
function run(pg, scale, ls, key) {
  const ev = pg.ev; let now = 0, titleSeen = false; const intervals = [];
  const C = { get titleSeen() { return titleSeen; } };
  const document = { querySelector: () => ({ content: key }) };
  const performance = { now: () => now * 1000 };
  const f = new Function('C', 'document', 'performance', 'setTimeout', 'clearTimeout', 'setInterval', 'clearInterval', 'localStorage', '__s7note',
    src + ';return {S:__s10,h:__s10h};');
  const env = f(C, document, performance, () => 0, () => {}, (fn) => { intervals.push(fn); return intervals.length; }, (i) => { intervals[i - 1] = null; }, ls, () => {});
  const S = env.S, tt = titleT(ev) * scale, st = pg.st.map(([a, b]) => [a * scale, b * scale]), rows = [];
  let i = 0, doneAt = null, lastTickT = 0, lastShown = null, lastLine = '';
  const blocked = t => st.some(([a, b]) => t > a && t < b);
  for (let tick = 1; tick < tt + 120; tick++) {
    while (i < ev.length && ev[i][0] * scale <= tick) { now = ev[i][0] * scale; env.h(ev[i][1]); if (now >= tt) titleSeen = true; i++; } // real hook order: __s10h runs before W() sets C.titleSeen
    now = tick; if (now >= tt) titleSeen = true;
    const blk = blocked(tick);
    if (!blk) { for (const fn of intervals) fn && fn(); lastTickT = tick; lastShown = !S.done && /about \d/.test(S.line) ? S.shown : null; lastLine = S.line; }
    // what JJ sees: the page repaints only on a free tick. Inside a block the last paint stays: S11's wheel keeps counting the
    // last shown value down and holds at 0:00, even when the hook has already ended the countdown during that block.
    const vis = lastShown != null ? Math.max(0, lastShown - (tick - lastTickT)) : null;
    const text = lastShown != null ? 'about ' + fmt(vis) + ' left' : lastLine.replace('Start-up: ', '').replace(/ \u00b7 now:.*/, '');
    rows.push({ t: tick, vis, text, truth: Math.max(0, tt - tick), step: S.steps && S.steps[S.step], blk });
    if (S.done && doneAt == null) doneAt = tick;
    if (S.done && !blk && tick > doneAt + 1) break;
  }
  return { rows, tt, doneAt, S };
}
const out = []; const say = s => out.push(s);
function median(a) { if (!a.length) return 0; const b = a.slice().sort((x, y) => x - y); return b[b.length >> 1]; }
function took(l) { const m = /took (\d+):(\d\d)/.exec(l || ''); return m ? 60 * +m[1] + +m[2] : 1e9; }
function fmt(s) { s = Math.max(0, Math.round(s)); return Math.floor(s / 60) + ':' + String(s % 60).padStart(2, '0'); }
const res = [];
function report(name, r) {
  const { rows, tt } = r; let firstNum = null, maxUp = 0, prev = null, zeroRun = 0, zeroMax = 0, errs = [];
  for (const x of rows) {
    if (x.vis != null && firstNum == null) firstNum = x.t;
    if (x.vis != null && prev != null && x.vis - prev > maxUp) maxUp = x.vis - prev; prev = x.vis != null ? x.vis : prev;
    if (x.t < tt) { if (x.vis != null && x.vis < 1 || /almost done|a bit longer/.test(x.text)) zeroRun++, zeroMax = Math.max(zeroMax, zeroRun); else zeroRun = 0; }
    if (x.vis != null && x.t >= tt * 0.25 && x.t < tt) errs.push(Math.abs(x.vis - x.truth) / Math.max(30, x.truth));
  }
  const after = rows.filter(x => x.t >= tt && x.vis != null && x.vis >= 1 && !x.blk), afterB = rows.filter(x => x.t >= tt && x.vis != null && x.vis >= 1 && x.blk), lob = rows.find(x => x.t === Math.ceil(tt));
  const neg = rows.some(x => /-\d/.test(x.text));
  say(`## ${name}`);
  say(`lobby at ${fmt(tt)} (${tt.toFixed(0)} s); countdown ended at ${r.doneAt} s; it says "${r.S.line}" (true ${fmt(tt)}, off by ${(Math.abs(took(r.S.line) - tt)).toFixed(0)} s)`);
  say(`first number at ${firstNum} s; at the lobby it shows "${lob ? lob.text : '?'}"; a non-zero time shown after the lobby: ${after.length} s on free ticks, ${afterB.length} s frozen inside a main-thread block (S11 wheel) (max ${fmt(Math.max(0, ...after.map(x => x.vis)))}); ` +
    `longest at 0:00/"almost done" before the lobby ${zeroMax} s; biggest rise ${maxUp.toFixed(1)} s/tick; negative: ${neg}; median error after 25% ${(median(errs) * 100).toFixed(0)}%, worst ${(Math.max(0, ...errs) * 100).toFixed(0)}%`);
  for (const q of [0.25, 0.4, 0.5, 0.6, 0.75, 0.9, 0.97]) { const x = rows.find(y => y.t === Math.round(tt * q)); if (x) say(`  ${q * 100}%: shows "${x.text}"${x.blk ? ' (main thread blocked, wheel)' : ''}, true ${fmt(x.truth)} (step ${x.step})`); }
  Object.assign(r, { afterB: afterB.length, tookOff: Math.abs(took(r.S.line) - tt), err: median(errs), worst: Math.max(0, ...errs), maxUp, neg, after: after.length, zeroMax, firstNum }); res.push(r); return r;
}
const L = { T25L: pages(H + 'T25-b93-25-test\\logs\\t25L.console.log'), T25P: pages(H + 'T25-b93-25-test\\logs\\t25P.console.log'),
  T29L: pages(H + 'T29-b93-29-test\\logs\\t29L.console.log'), T29P: pages(H + 'T29-b93-29-test\\logs\\t29P.console.log') };
for (const k in L) say(`log ${k}: ${L[k].length} pages, lobby at ${L[k].map(p => (titleT(p.ev) || 0).toFixed(1) + ' s').join(', ')}, stalls ${L[k].map(p => p.st.length).join('/')}`);
for (const [dev, sc] of [['PC x1', 1], ['Chromebook x4', 4]]) for (const k of ['T29L', 'T29P', 'T25L', 'T25P']) {
  const [cold, f5] = L[k]; let ls = makeLS();
  report(`${dev}, ${k} first start on an empty device (no options.txt, no history)`, run(cold, sc, ls, k));
  ls.setItem('mc:/options.txt', OPTS);
  report(`${dev}, ${k} F5 (history: that cold start)`, run(f5, sc, ls, k));
  report(`${dev}, ${k} second F5 (history: a warm start)`, run(f5, sc, ls, k));
  const other = k === 'T29L' ? 'T25L' : k === 'T29P' ? 'T25P' : k === 'T25L' ? 'T29L' : 'T29P';
  report(`${dev}, new build (${other} cold) on that device`, run(L[other][0], sc, ls, other + '-new'));
}
const tookOk = res.every(r => r.tookOff <= 2), safe = res.every(r => !r.neg && r.maxUp <= 3.01), lobbyOk = res.every(r => r.after <= 1 && r.afterB <= 10), zeroOk = res.every(r => r.zeroMax <= Math.max(15, 0.15 * r.tt));
say(`\nSUMMARY: ${res.length} runs. no negative: ${res.every(r => !r.neg)}; rise <= 3 s/tick: ${res.every(r => r.maxUp <= 3.01)}; ` +
  `after the lobby no non-zero time on a free tick > 1 s, none > 10 s inside a block: ${lobbyOk} (free ${res.map(r => r.after).join(' ')}; blocked ${res.map(r => r.afterB).join(' ')}); never at 0:00/'almost done' longer than max(15 s, 15% of the start) before the lobby: ${zeroOk} (${res.map(r => r.zeroMax).join(' ')})`);
say(`median error per run: ${res.map(r => (r.err * 100).toFixed(0) + '%').join(' ')}; worst per run: ${res.map(r => (r.worst * 100).toFixed(0) + '%').join(' ')}`);
const cold = res.filter((r, j) => j % 4 === 0), accOk = cold.every(r => r.err <= 0.35);
say(`first-start median error <= 35%: ${accOk} (${cold.map(r => (r.err * 100).toFixed(0) + '%').join(' ')})`);
say(`'Start-up took' within 2 s of the lobby: ${tookOk} (${res.map(r => r.tookOff.toFixed(0)).join(' ')})`);
say(tookOk && safe && lobbyOk && zeroOk && accOk ? 'ALL PASS' : 'FAIL');
const txt = out.join('\n'); console.log(txt); if (process.argv[3]) fs.writeFileSync(process.argv[3], txt);
