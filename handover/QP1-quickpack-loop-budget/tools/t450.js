// QP1: offline test of recipe 450's background-time accounting (helper from mk450.py, wrapper rebuilt the same way).
const kc = require('./qp1-helper.js');
let fake = 0; const realNow = performance.now.bind(performance);
performance.now = () => fake;
// a runtime with the 450a wrapper shape: __qp1Step burns `cost` ms of fake time
function mkRt() {
  return {
    _bgActiveFiber: null, cost: 4,
    __qp1Step(e) { fake += this.cost; return 1; },
    stepBackgroundThreads(e) { if (this._bgActiveFiber || this.__qp1In) return this.__qp1Step(e); var __q0 = performance.now(); this.__qp1In = 1; try { return this.__qp1Step(e) } finally { this.__qp1In = 0; var __q1 = performance.now() - __q0; if (__q1 > .02) { var __h = this.__qp1H || (this.__qp1H = []); this.__qp1Cum = (this.__qp1Cum || 0) + __q1; __h.push(__q0, __q0 + __q1, this.__qp1Cum); __h.length > 49152 && __h.splice(0, 24576) } } },
  };
}
let ok = 0, bad = 0; const lines = [];
const oi = console.info; console.info = (m) => lines.push(m);
function eq(name, got, want) { const p = Math.abs(got - want) < 1e-6; p ? ok++ : bad++; oi((p ? 'ok   ' : 'FAIL ') + name + ' got ' + got + ' want ' + want); }
// 1: no history -> 0
let n = mkRt(); eq('no history', kc.qp1BgSince(n, 0, null, 10), 0);
// 2: bg before loop start is not charged; bg inside is
n = mkRt(); fake = 0; n.stepBackgroundThreads(4); /* 0..4 */ fake = 10; const t0 = fake; // loop starts at 10
for (let i = 0; i < 100; i++) { fake += 1; n.stepBackgroundThreads(4); } // 100 x (1 own + 4 bg)
eq('bg since loop start', kc.qp1BgSince(n, t0, null, fake - t0), 400);
// 3: loop starting in the middle of an interval only counts the part after it
eq('start inside interval', kc.qp1BgSince(n, 13, null, fake - 13), 400 - 2 + 0); // interval 11..15: 2 ms after t=13, plus 99 later
// 4: loop after all intervals -> 0
eq('after all', kc.qp1BgSince(n, fake + 1, null, 1), 0);
// 5: the budget case: 12.5 s wall, 0.5 s own -> under budget, one [QP1] line per method
n = mkRt(); fake = 0; const a = { cls: 'net/minecraft/client/gui/font/FontSet', m: 'fastSelectProviders' };
n.cost = 4.8; const ts = fake; for (let i = 0; i < 2500; i++) { fake += 0.2; n.stepBackgroundThreads(4); }
const s = fake - ts; const g = kc.qp1BgSince(n, ts, a, s);
eq('own time', Math.round(s - g), 500);
eq('one line', lines.length, 1); kc.qp1BgSince(n, ts, a, s); eq('still one line', lines.length, 1);
oi('line: ' + lines[0]);
// 6: a real runaway loop (all own time) is still over budget
n = mkRt(); fake = 0; n.stepBackgroundThreads(4); const tr = fake; fake += 13000;
eq('runaway charged in full', 13000 - kc.qp1BgSince(n, tr, { cls: 'x/Y', m: 'spin' }, 13000), 13000);
// 7: nested call from inside a background fiber is not recorded twice
n = mkRt(); fake = 0; n._bgActiveFiber = {}; n.stepBackgroundThreads(4); eq('fiber not recorded', (n.__qp1H || []).length, 0);
// 8: history trimmed past 16384 entries keeps working
n = mkRt(); fake = 0; n.cost = 1; for (let i = 0; i < 17000; i++) { fake += 1; n.stepBackgroundThreads(1); }
const tl = fake - 100; eq('after trim', kc.qp1BgSince(n, tl, null, 100), 50);
performance.now = realNow;
oi(ok + ' ok, ' + bad + ' FAIL'); process.exit(bad ? 1 : 0);

