// S33: direct equality test of recipe 633's intrinsic against the old one, cut as text from the recipe JSON.
// Inputs: every CONSTANT_Utf8 string of the 6000-class corpus (class names, descriptors, member names, string
// literals), each with 12 char pairs, in 3 orders (straight, interleaved pairs, reversed), twice (hits), plus edge
// cases. Also runs with the cap set to 64 to cover clears. Mutants mutK/mutV must differ.
// usage: KiroCrew.exe t633c.js COMBINED_TRANSLATOR.js
'use strict';
const fs = require('fs'), path = require('path');
// SPL1 copy: S points at S33's folder (corpus, recipe); the 'new' text is cut from the COMBINED translator (argv[2]).
const S = String.raw`C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup`;
const rec = JSON.parse(fs.readFileSync(path.join(S, 'recipes', '633-S33-string-replace-cc-memo.json'), 'utf8'))[0];
{ const TR = fs.readFileSync(process.argv[2], 'utf8'), n = TR.split(rec.replacement).length - 1, na = TR.split(rec.anchor).length - 1; console.log('combined ' + process.argv[2] + ': 633 replacement x' + n + ', anchor x' + na); if (n !== 1 || na !== 0) throw new Error('633 not exactly once in combined translator'); const i = TR.indexOf(rec.replacement); rec.replacement = TR.slice(i, i + rec.replacement.length); }
const K = 'if(void 0!==S33c&&S33c.k===S33k)return S33c.v;';
const mk = txt => { delete globalThis.__s33rm; return new Function('return {' + txt + '}')()['replace(CC)Ljava/lang/String;'](null); };
const variants = {
  old: rec.anchor, new: rec.replacement, cap64: rec.replacement.replace('32768<=S33m.size', '64<=S33m.size'),
  mutK: rec.replacement.replace(K, 'if(void 0!==S33c)return S33c.v;'), mutV: rec.replacement.replace(K, 'if(void 0!==S33c&&S33c.k===S33k)return t;'), mutR: rec.replacement.replace('t.replaceAll(a,', 't.replace(a,'),
};
if (variants.cap64 === rec.replacement || variants.mutK === rec.replacement || variants.mutV === rec.replacement || variants.mutR === rec.replacement) throw new Error('variant text not applied');
// corpus strings: CONSTANT_Utf8 (modified UTF-8 decoded leniently)
const bin = fs.readFileSync(path.join(S, 'logs', 'corpus.bin'));
const strs = new Set(); let n = bin.readUInt32LE(0), o = 4;
for (let c = 0; c < n; c++) {
  const L = bin.readUInt32LE(o); o += 4; const b = bin.subarray(o, o + L); o += L;
  let p = 10; const cnt = b.readUInt16BE(8);
  for (let i = 1; i < cnt; i++) {
    const tag = b[p++];
    if (tag === 1) { const l = b.readUInt16BE(p); p += 2; strs.add(b.toString('utf8', p, p + l)); p += l; }
    else if (tag === 5 || tag === 6) { p += 8; i++; }
    else if (tag === 7 || tag === 8 || tag === 16 || tag === 19 || tag === 20) p += 2;
    else if (tag === 15) p += 3;
    else p += 4;
  }
}
const edge = ['', '.', '/', '..//..', 'a', 'L;', 'x'.repeat(256), 'x.'.repeat(128), 'y/'.repeat(129), '\uD83D\uDE00.\uD83D\uDE00', '\u00e9L\u00e9', '\0;\0', 'java.lang.String', 'java/lang/String'];
const list = [...strs, ...edge];
const P = [[47, 46], [46, 47], [36, 46], [47, 47], [76, 233], [59, 0], [233, 76], [47, 36], [0xD83D, 46], [46, 65536 + 47], [-46, 47], [65536 + 46, 47]];
const order = [];
for (const s of list) for (const [a, b] of P) order.push([s, a, b]);
for (let i = 0; i < list.length; i++) { const s = list[i], q = P[i % P.length], r = P[(i * 7 + 3) % P.length]; order.push([s, q[0], q[1]], [s, r[0], r[1]], [s, q[0], q[1]]); }
for (let i = list.length - 1; i >= 0; i--) order.push([list[i], 46, 47], [list[i], 47, 46]);
const all = order.concat(order);
function run(fn) { const out = new Array(all.length); for (let i = 0; i < all.length; i++) { const [s, a, b] = all[i]; out[i] = fn(null, s, a, b); } return out; }
const res = {}; for (const k in variants) { const f = mk(variants[k]); res[k] = run(f); res[k + '_size'] = globalThis.__s33rm ? globalThis.__s33rm.size : null; }
const diff = (x, y) => { let d = 0; for (let i = 0; i < x.length; i++) if (x[i] !== y[i] || typeof x[i] !== typeof y[i]) d++; return d; };
// non-string receiver (never seen on the page, but the old path must be kept): an object with split/indexOf
const objOld = mk(variants.old), objNew = mk(variants.new);
const ob = { indexOf() { return 0; }, split() { return ['p', 'q']; }, length: 3 };
const nonStr = objOld(null, ob, 46, 47) === objNew(null, ob, 46, 47) && objNew(null, ob, 46, 47) === 'p/q';
const r = { strings: list.length, calls: all.length, new_vs_old: diff(res.old, res.new), cap64_vs_old: diff(res.old, res.cap64), mutK_vs_old: diff(res.old, res.mutK), mutV_vs_old: diff(res.old, res.mutV), mutR_vs_old: diff(res.old, res.mutR),
  memo_size_new: res.new_size, memo_size_cap64: res.cap64_size, nonStringReceiverSame: nonStr };
console.log(JSON.stringify(r));
// timing on the corpus: same calls, 3 rounds each
for (let round = 0; round < 3; round++) for (const k of ['old', 'new']) { const f = mk(variants[k]); const t0 = process.hrtime.bigint(); run(f); run(f); console.log('time corpus (98k mostly distinct strings)', k, (Number(process.hrtime.bigint() - t0) / 1e6).toFixed(1), 'ms for', 2 * all.length, 'calls'); }
// hot case like the profile's caller (Class.getName().replace('.', '/')): 3000 dotted class names, 300 passes
const hot = [...strs].filter(s => s.indexOf('/') > 0 && s.length < 120 && s.indexOf(';') < 0).slice(0, 3000).map(s => s.replaceAll('/', '.'));
for (let round = 0; round < 3; round++) for (const k of ['old', 'new']) { const f = mk(variants[k]); let x = 0; const t0 = process.hrtime.bigint(); for (let p = 0; p < 300; p++) for (let i = 0; i < hot.length; i++) x += f(null, hot[i], 46, 47).length; console.log('time hot (' + hot.length + ' class names x300)', k, (Number(process.hrtime.bigint() - t0) / 1e6).toFixed(1), 'ms', x); }

