// C12 offline bit-exact test, wasm side. Loads the C12 wasm build of C2ME's natives (no imports), copies each case's
// native data (written by the Java side with C12's BindingsTemplate layout code) into wasm linear memory, calls the
// 26.3 kernels and compares the float bits with 26.3 Java's results. Run with KiroCrew's Electron as Node:
//   $env:ELECTRON_RUN_AS_NODE=1; & "C:\Program Files\KiroCrew\KiroCrew.exe" run-wasm.mjs <wasm> <cases.bin> [report.json]
import fs from 'node:fs';

const [wasmPath, casePath, reportPath] = process.argv.slice(2);
const { instance } = await WebAssembly.instantiate(fs.readFileSync(wasmPath), {});
const ex = instance.exports;
const mem = ex.memory;
const buf = fs.readFileSync(casePath);
const dv = new DataView(buf.buffer, buf.byteOffset, buf.byteLength);
let p = 0;
const u8 = () => dv.getUint8(p++);
const i32 = () => { const v = dv.getInt32(p, true); p += 4; return v; };
const f64 = () => { const v = dv.getFloat64(p, true); p += 8; return v; };
const f32bits = () => { const v = dv.getUint32(p, true); p += 4; return v; };
const heap = (Number(ex.__heap_base.value) + 63) & ~63;
const DATA = heap, BUF = heap + (1 << 20);
const scratch = new DataView(new ArrayBuffer(4));
const bitsOf = (f) => { scratch.setFloat32(0, f, true); return scratch.getUint32(0, true); };
const kernels = {
  get: ex.c2me_natives_noise_stack_263_get_generic,
  vol: ex.c2me_natives_noise_stack_263_add_to_volume_generic,
  end: ex.c2me_natives_end_islands_263_sample_generic,
};
const stats = { stackPoints: 0, stackPointMismatch: 0, volumes: 0, volumeValues: 0, volumeMismatch: 0, endPoints: 0, endNonTrivial: 0, endMismatch: 0, cases: 0 };
const firstMismatches = [];
function loadData() {
  const n = i32();
  new Uint8Array(mem.buffer, DATA, n).set(buf.subarray(p, p + n));
  if (process.env.C12_NEGATIVE === '2') { const q = new Uint8Array(mem.buffer, DATA + n - 256, 256); const s = q[3]; q[3] = q[200]; q[200] = s; }
  else if (process.env.C12_NEGATIVE) { const h = new Int32Array(mem.buffer, DATA, 2); if (n > 128 && h[0] < 64) h[1] ^= 1; else new Uint8Array(mem.buffer, DATA + 64, 1)[0] ^= 0x7; }
  p += n;
}
for (;;) {
  const type = u8();
  if (type === 0) break;
  loadData();
  stats.cases++;
  const n = i32();
  if (type === 1) {
    for (let i = 0; i < n; i++) {
      const x = f64(), y = f64(), z = f64(), exp = f32bits();
      const got = bitsOf(kernels.get(DATA, x, y, z));
      stats.stackPoints++;
      if (got !== exp) { stats.stackPointMismatch++; if (firstMismatches.length < 20) firstMismatches.push({ k: 'get', x, y, z, exp, got }); }
    }
  } else if (type === 2) {
    for (let v = 0; v < n; v++) {
      const sx = i32(), sy = i32(), sz = i32(), mx = i32(), my = i32(), mz = i32(), stx = i32(), sty = i32(), stz = i32();
      const xz = f64(), ys = f64();
      const amp = dv.getFloat32(p, true); p += 4;
      const overwrite = i32(), total = i32();
      const fa = new Uint32Array(mem.buffer, BUF, total);
      for (let i = 0; i < total; i++) fa[i] = f32bits();
      // the game calls the kernel in add mode after fill(0.0F) (overwrite cases arrive pre-zeroed); also exercise the
      // kernel's own overwrite flag on those cases
      kernels.vol(DATA, BUF, mx, my, mz, stx, sty, stz, sx, sy, sz, xz, ys, amp, overwrite);
      const out = new Uint32Array(mem.buffer, BUF, total);
      stats.volumes++;
      for (let i = 0; i < total; i++) {
        const exp = f32bits();
        stats.volumeValues++;
        if (out[i] !== exp) { stats.volumeMismatch++; if (firstMismatches.length < 20) firstMismatches.push({ k: 'vol', v, i, exp, got: out[i], sx, sy, sz, mx, my, mz, xz, ys, amp }); }
      }
    }
  } else if (type === 3) {
    for (let i = 0; i < n; i++) {
      const bx = i32(), bz = i32(), exp = f32bits();
      const got = bitsOf(kernels.end(DATA, bx, bz));
      stats.endPoints++;
      if (exp !== bitsOf(-0.84375)) stats.endNonTrivial++;
      if (got !== exp) { stats.endMismatch++; if (firstMismatches.length < 20) firstMismatches.push({ k: 'end', bx, bz, exp, got }); }
    }
  } else throw new Error('bad case type ' + type + ' at ' + p);
}
const isa = ex.c2me_natives_get_system_isa(0);
const report = { wasm: wasmPath, caseFile: casePath, isa, ...stats, mismatches: stats.stackPointMismatch + stats.volumeMismatch + stats.endMismatch, firstMismatches };
console.log(JSON.stringify(report, null, 1));
if (reportPath) fs.writeFileSync(reportPath, JSON.stringify(report, null, 1));
process.exit(report.mismatches === 0 ? 0 : 1);
