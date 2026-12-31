// CMP1 harness: runs the translator's own zip inflate function u() (old b93-32 vs recipe 645 vs mutants) on every
// nested jar and >4 MB entry of JJ's 140 mod jars, with the page's own js_simd_kernels.js + its wasm, under KiroCrew's
// Node. Reference = Node zlib.inflateRawSync. usage: KiroCrew.exe h645.js <variant.js> <out.txt> [reps]
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const C = path.join(__dirname, '..');
const [trPath, outPath, repsS] = process.argv.slice(2); const reps = +(repsS || 3);
// the page's SIMD kernels (boot q() puts the wasm base64 in place of the placeholder the same way)
const kern = fs.readFileSync(process.env.CMP1_KERNEL || path.join(C, 'src', 'b32L', 'all_js_simd_kernels'), 'utf8')
  .split('__MC_WASM_B64_js_simd_kernels_0__').join(fs.readFileSync(path.join(C, 'src', 'rest', 'wasm_b64_js_simd_kernels_0')).toString('base64'));
(0, eval)(kern);
const simd = globalThis.__mcWebSimd; if (!simd || !simd.inflateJs) throw new Error('no simd');
let wasmOk = 0, wasmNull = 0; const orig = simd.inflateJs;
simd.inflateJs = function () { const r = orig.apply(this, arguments); r ? wasmOk++ : wasmNull++; return r; };
require(path.resolve(trPath));
const U = globalThis.__cmpU, Po = globalThis.__cmpPo; if (!U || !Po) throw new Error('export missing');
const bin = fs.readFileSync(path.join(C, 'logs', 'corpus.bin'));
let n = bin.readUInt32LE(0), o = 4; const ents = [];
for (let i = 0; i < n; i++) { let L = bin.readUInt32LE(o); o += 4; const name = bin.toString('utf8', o, o + L); o += L; L = bin.readUInt32LE(o); o += 4; const comp = new Uint8Array(bin.subarray(o, o + L)); o += L; const size = bin.readUInt32LE(o); o += 4; ents.push({ name, comp, size }); }
const sha = b => crypto.createHash('sha256').update(b).digest('hex').slice(0, 16);
let out = '', bad = 0, tU = 0, tPo = 0, tW = 0, big = { n: 0, ms: 0, poMs: 0 };
const infos = console.info; let cmpLines = 0; console.info = function (m) { if (String(m).indexOf('[CMP1]') >= 0) cmpLines++; };
for (const e of ents) {
  const ref = sha(zlib.inflateRawSync(e.comp));
  let best = 1e9, got = null;
  for (let r = 0; r < reps; r++) { const t0 = process.hrtime.bigint(); const b = U(e.comp, e.size); const ms = Number(process.hrtime.bigint() - t0) / 1e6; if (ms < best) best = ms; got = b; }
  const h = sha(Buffer.from(got.buffer, got.byteOffset, got.byteLength));
  let poBest = 1e9; for (let r = 0; r < reps; r++) { const t0 = process.hrtime.bigint(); Po(e.comp, e.size); const ms = Number(process.hrtime.bigint() - t0) / 1e6; if (ms < poBest) poBest = ms; }
  tU += best; tPo += poBest;
  if (e.size > 4194304 || e.comp.length > 4194304) { big.n++; big.ms += best; big.poMs += poBest; }
  if (h !== ref || got.byteLength !== e.size) bad++;
  out += `${h === ref ? 'ok ' : 'BAD'} ${e.size} ${h} ${ref} u=${best.toFixed(1)}ms po=${poBest.toFixed(1)}ms ${e.name}\n`;
}
console.info = infos;
const sum = { variant: path.basename(trPath), kernel: path.basename(process.env.CMP1_KERNEL || 'b32 kernel'), entries: ents.length, bad, uMs: Math.round(tU), poMs: Math.round(tPo), over4MB: { n: big.n, uMs: Math.round(big.ms), poMs: Math.round(big.poMs) }, wasmCalls: wasmOk, wasmNull, cmp1Lines: cmpLines, reps };
out += JSON.stringify(sum) + '\n'; fs.writeFileSync(outPath, out); console.log(JSON.stringify(sum));
