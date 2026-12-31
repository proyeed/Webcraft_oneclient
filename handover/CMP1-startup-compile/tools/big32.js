// CMP1 measurement only (not shipped): wasm inflate of the two nested jars over 32 MB if the kernel's 32 MB space were
// larger. Kernel text copy with D and the input cap raised; output checked against zlib.
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib'), crypto = require('crypto');
const C = path.join(__dirname, '..');
let k = fs.readFileSync(path.join(C, 'src', 'b32L', 'all_js_simd_kernels'), 'utf8')
  .split('__MC_WASM_B64_js_simd_kernels_0__').join(fs.readFileSync(path.join(C, 'src', 'rest', 'wasm_b64_js_simd_kernels_0')).toString('base64'));
if (k.split('D=33554432').length !== 2 || k.split('33488896<B').length !== 2) throw new Error('anchor');
k = k.replace('D=33554432', 'D=268435456').replace('33488896<B', '268369920<B');
(0, eval)(k); const s = globalThis.__mcWebSimd;
const bin = fs.readFileSync(path.join(C, 'logs', 'corpus.bin')); let n = bin.readUInt32LE(0), o = 4;
const sha = b => crypto.createHash('sha256').update(b).digest('hex').slice(0, 16);
for (let i = 0; i < n; i++) { let L = bin.readUInt32LE(o); o += 4; const name = bin.toString('utf8', o, o + L); o += L; L = bin.readUInt32LE(o); o += 4; const comp = new Uint8Array(bin.subarray(o, o + L)); o += L; const size = bin.readUInt32LE(o); o += 4;
  if (size < 33554432 || name.indexOf('META-INF/jars/') < 0) continue;
  let best = 1e9, r; for (let j = 0; j < 5; j++) { const t0 = process.hrtime.bigint(); r = s.inflateJs(comp, 0, comp.length, 2, size); best = Math.min(best, Number(process.hrtime.bigint() - t0) / 1e6); }
  console.log(name, size, 'wasm', best.toFixed(1) + 'ms', sha(Buffer.from(r.buffer, r.byteOffset, r.byteLength)) === sha(zlib.inflateRawSync(comp)) ? 'same as zlib' : 'DIFF');
}
