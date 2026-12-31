// S32: micro-benchmark of the hooked-method wrapper shape, old vs recipe-620 listener lookup (texts from the recipe).
// 4,000 wrappers (megamorphic call site, like the real ~3,000), real-looking keys, tn with 12 keys and an with 5
// (S21's diag 598 counts), plus 1 in 400 called wrappers with a before-listener (listener runs).
// usage (ELECTRON_RUN_AS_NODE=1): KiroCrew.exe bench620.js RECIPE.json [rounds]
const fs = require('fs');
const R = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const by = {}; for (const e of R) by[e.id.split('-')[1]] = e;
const ROUNDS = +process.argv[3] || 7;
function mk(nw) {
  const d = nw ? by['620d'].replacement : by['620d'].anchor, e = nw ? by['620e'].replacement : by['620e'].anchor;
  const src = (nw ? by['620a'].replacement : by['620a'].anchor) +
    'var C=null;function make(f,h,dd,G){let ' + d + 'h&&dd._restoredInit&&2!==dd.initState&&t._ensureInitialized(dd),null!==C&&C.set(f,C.get(f)+1),null===g&&(g=G);' +
    e + 'if(l){var o=h?a:[e].concat(a);for(let e=0;e<l.length;e++)l[e](t,o)}var u=h?g(t,...a):g(t,e,...a);' +
    'if(s){var c=h?a:[e].concat(a);for(let e=0;e<s.length;e++)s[e](t,c,u)}return u});return r}' +
    'return {make:make,tn:tn,an:an};';
  return new Function(src.replace('console.info(', '(function(){})('))();
}
const N = 4000, keys = []; for (let i = 0; i < N; i++) keys.push('net/minecraft/client/renderer/block/C' + (i % 300) + '.method' + i + '(Lnet/minecraft/core/BlockPos;I)V');
// call order: xorshift (shifts only), precomputed
const ORDER = new Uint16Array(1 << 20); { let x = 7; for (let i = 0; i < ORDER.length; i++) { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; ORDER[i] = x % N; } }
function setup(nw) {
  const w = mk(nw); let hits = 0; const lis = () => { hits++; };
  for (let i = 0; i < 12; i++) w.tn.set('x/T' + i + '.k()V', [lis]);
  for (let i = 0; i < 5; i++) w.an.set('x/A' + i + '.k()V', [lis]);
  for (let i = 0; i < N; i += 400) w.tn.set(keys[i], [lis]);
  const dd = []; for (let i = 0; i < 64; i++) { const o = { _restoredInit: false, initState: 2 }; o['p' + i] = i; dd.push(o); }
  const gs = [(t, e, x, y) => (x | 0) + (y | 0), (t, e, x) => x, (t, x, y) => x ^ y, (t, e) => 1];
  const W = keys.map((k, i) => w.make(k, (i & 3) === 2, dd[i & 63], gs[i & 3]));
  return { W, hit: () => hits };
}
function bench(S, calls) {
  const W = S.W, M = ORDER.length - 1; let acc = 0; const t0 = process.hrtime.bigint();
  for (let i = 0; i < calls; i++) acc += W[ORDER[i & M]](null, i, 3, 4) | 0;
  return [Number(process.hrtime.bigint() - t0) / calls, acc];
}
const old = setup(false), nw = setup(true), CALLS = 20 * 1000 * 1000, res = { old: [], new: [] };
bench(old, 2 * 1000 * 1000); bench(nw, 2 * 1000 * 1000);
for (let r = 0; r < ROUNDS; r++) {
  const a = bench(old, CALLS), b = bench(nw, CALLS);
  if (a[1] !== b[1]) throw new Error('results differ');
  res.old.push(+a[0].toFixed(2)); res.new.push(+b[0].toFixed(2));
}
const med = x => x.slice().sort((p, q) => p - q)[x.length >> 1];
console.log(JSON.stringify({ calls_per_round: CALLS, ns_per_call: res, median_old: med(res.old), median_new: med(res.new), delta_ns: +(med(res.old) - med(res.new)).toFixed(2), listener_hits_old: old.hit(), listener_hits_new: nw.hit() }));
