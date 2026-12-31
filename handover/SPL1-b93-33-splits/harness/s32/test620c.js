// S32: offline equality test for recipe 620, built from the recipe's own anchor (old) and replacement (new) texts.
// Two worlds (old, new) get the same random sequence of: add a before-listener (preWatch), add an after-listener (nn),
// and call a wrapper. At every wrapper call the l / s each world's wrapper uses must be: the same "absent"/"present",
// the very object tn.get(f) / an.get(f) returns in that world right now, and the same listener contents.
// Also runs deliberately broken variants, which must be caught.
// usage (ELECTRON_RUN_AS_NODE=1): KiroCrew.exe test620c.js RECIPE.json COMBINED_TRANSLATOR.js
const fs = require('fs');
const R = JSON.parse(fs.readFileSync(process.argv[2], 'utf8')); const by = {}; for (const e of R) by[e.id.split('-')[1]] = e;
// SPL1 copy: the "new" world takes each 620 text verbatim from the COMBINED translator (argv[3]) at the place the
// recipe's replacement sits; it must occur there exactly once and its anchor must be gone. Old world = recipe anchors.
const TR = fs.readFileSync(process.argv[3], 'utf8');
const CT = {}; for (const e of R) { const k = e.id.split('-')[1], i = TR.indexOf(e.replacement), n = TR.split(e.replacement).length - 1, na = TR.split(e.anchor).length - 1;
  console.log('combined ' + e.id + ': replacement x' + n + ' at ' + i + ', anchor x' + na); if (n !== 1 || na !== 0) throw new Error(e.id + ' not exactly once in combined translator');
  CT[k] = TR.slice(i, i + e.replacement.length); }
const T = (id, nw) => nw ? CT[id] : by[id].anchor;
function world(nw, breakIt) {
  let a = T('620a', nw), b = T('620b', nw), c = T('620c', nw), d = T('620d', nw), e = T('620e', nw);
  if (breakIt === 'noBump') c = c.replace(',S32tg++', '');
  if (breakIt === 'cacheAbsent') e = e.replace('S32lv===S32tg?void 0:', 'S32lv!==-1?void 0:');
  if (breakIt === 'swap') e = e.replace('S32s=an.get(f)', 'S32s=tn.get(f)');
  const src = a + '\n' + b + '}\n' + 'var o={' + c + '}};\n' +
    'function mkWrapper(f){var C=null;let ' + d + e + 'return [l,s]});return r}\n' +
    'return {nn:nn,preWatch:o.preWatch,mkWrapper:mkWrapper,tget:function(k){return tn.get(k)},aget:function(k){return an.get(k)}};';
  return new Function(src)();
}
function rng(seed) { let x = seed >>> 0 || 1; return () => { x ^= x << 13; x >>>= 0; x ^= x >>> 17; x ^= x << 5; x >>>= 0; return x / 4294967296; }; }
function run(breakIt, seed, ops) {
  const W = [world(false), world(true, breakIt)], rnd = rng(seed);
  const keys = []; for (let i = 0; i < 300; i++) keys.push(['net/minecraft/c' + (i % 7), 'm' + i + '(I)V']);
  const wr = []; for (let i = 0; i < 600; i++) { const k = keys[i % keys.length]; wr.push([k, W.map(w => w.mkWrapper(k[0] + '.' + k[1]))]); }
  let calls = 0, diffs = 0, present = 0, adds = 0, first = null;
  for (let op = 0; op < ops; op++) {
    const x = rnd();
    if (x < 0.004) { const k = keys[(rnd() * keys.length) | 0], id = 'L' + op; adds++;
      for (const w of W) (x < 0.002 ? w.preWatch : w.nn)(k[0], k[1], id); continue; }
    const [k, fns] = wr[(rnd() * wr.length) | 0], f = k[0] + '.' + k[1]; calls++;
    const got = fns.map(fn => fn());
    for (let j = 0; j < 2; j++) {
      const ref = [W[0].tget(f), W[0].aget(f)][j], o = got[0][j], nwv = got[1][j], nref = [W[1].tget(f), W[1].aget(f)][j];
      const ok = o === ref && nwv === nref && (o === undefined) === (nwv === undefined) && JSON.stringify(o) === JSON.stringify(nwv);
      if (o !== undefined) present++;
      if (!ok) { diffs++; if (!first) first = { op, f, j, old: JSON.stringify(o), new: JSON.stringify(nwv) }; }
    }
  }
  return { variant: breakIt || 'recipe', seed, ops, calls, adds, presentChecks: present, diffs, first };
}
const res = [];
for (const s of [1, 2, 3, 42, 620]) res.push(run(null, s, 200000));
for (const b of ['noBump', 'cacheAbsent', 'swap']) res.push(run(b, 7, 200000));
for (const r of res) console.log(JSON.stringify(r));
const good = res.filter(r => r.variant === 'recipe'), bad = res.filter(r => r.variant !== 'recipe');
console.log('recipe diffs', good.reduce((a, r) => a + r.diffs, 0), 'broken variants caught', bad.filter(r => r.diffs > 0).length + '/' + bad.length);

