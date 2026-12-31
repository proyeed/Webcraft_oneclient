// RLD1 offline test of recipe 396: (a) the boot:6 wasm wrapper on the real beta.93 engine wasm, (b) the healthFlags rewrite
// taken from the BUILT runtime.js (work\chk\runtime.js). Run with KiroCrew.exe (ELECTRON_RUN_AS_NODE=1).
const fs = require('fs'), path = require('path'), vm = require('vm');
const O = 'C:\\Users\\JJ\\.kiro\\crew\\workspace\\webcraft-goal\\handover\\RLD1-false-webgpu-reload';
let pass = 0, fail = 0; const ok = (c, m) => { (c ? pass++ : fail++); console.log((c ? 'PASS ' : 'FAIL ') + m); };
// (a)
const wasm = fs.readFileSync(path.join(O, 'src', 'p-engine-wasm.bin'));
const orig = new Uint8Array(wasm); const u = new Uint8Array(orig); // copy
const logs = [];
const ctx = { window: {}, console: { info: m => logs.push(m), warn: m => logs.push('W ' + m) }, WebAssembly: { compile: async () => 'compiled', instantiate: async () => 'inst' }, Promise, Uint8Array, ArrayBuffer, Array };
ctx.window.WebAssembly = ctx.WebAssembly; vm.createContext(ctx);
vm.runInContext(fs.readFileSync(path.join(O, 'tools', 'wrap396.js'), 'utf8'), ctx);
const fix = ctx.window.__rld1FixWasm;
const t0 = Date.now(); fix(u); const ms = Date.now() - t0;
let diff = []; for (let i = 0; i < u.length; i++) if (u[i] !== orig[i]) diff.push(i);
ok(ctx.window.__rld1Wasm.patched === 1 && diff.length === 2, 'wasm patched once, ' + diff.length + ' bytes changed at ' + diff + ' (' + ms + ' ms scan)');
ok(u[diff[0] - 1] === 0x41 && u[diff[0]] === 0x80 && u[diff[1]] === 0x00 && u[diff[1] + 1] === 0x4e, 'i32.const 300 -> i32.const 0 (80 00), followed by i32.ge_s');
fix(u); ok(ctx.window.__rld1Wasm.already === 1, 'second pass sees it already patched');
const small = new Uint8Array([0, 97, 115, 109, 1, 0, 0, 0]); ok(fix(small) === small && ctx.window.__rld1Wasm.seen === 2, 'small wasm modules untouched');
let v1 = null, v2 = null;
try { v1 = WebAssembly.validate(orig, { builtins: ['js-string'] }); v2 = WebAssembly.validate(u, { builtins: ['js-string'] }); } catch (e) { console.log('validate threw', String(e)); }
console.log('WebAssembly.validate original', v1, 'patched', v2);
ok(v1 === v2, 'patched wasm validates the same as the original (' + v2 + ')');
console.log(logs.join('\n'));
// (b)
const rt = fs.readFileSync(path.join(O, 'work', 'chk', 'runtime.js'), 'utf8');
const i = rt.indexOf('function repairOfflineAssetBody0(body){'); let j = rt.indexOf('function repairOfflineAssetBody(body)', i);
const fsrc = rt.slice(i, j);
const repair = new Function(fsrc + ';return repairOfflineAssetBody0;')();
const s = wasm.toString('latin1'); const k = s.indexOf("{var s=window.__minecraftWebGpuState||'';if(s.indexOf('lost')");
const body = Buffer.from(s.slice(k, s.indexOf('}return window.__mcgpu?window.__mcgpu.errors:0;}', k) + 48), 'latin1').toString('utf8');
console.log('healthFlags body from the wasm:', body);
const nb = repair(body); ok(nb !== body && nb.includes('__rld1E'), 'healthFlags body rewritten');
ok(repair('{return 1;}') === '{return 1;}', 'other bodies untouched');
const W = { __minecraftWebGpuState: 'ready', __mcgpu: { frames: 10, errors: 0, lost: false, lastError: '' } };
const hf = new Function('window', 'console', nb); const con = { warn: m => console.log('   warn:', m) };
ok(hf(W, con) === 0, 'good frame, no errors -> 0');
W.__mcgpu.frames = 11; ok(hf(W, con) === 0, 'next good frame -> 0 (snapshot errors=0)');
ok(hf(W, con) === 0, 'failing frame (no present), no new GPU errors -> 0 (JVM-side failure is not a GPU failure)');
W.__mcgpu.errors = 2; W.__mcgpu.lastError = 'validation x';
ok(hf(W, con) === -1, 'failing frame with 2 new WebGPU errors since the last present -> -1 (GPU failure)');
W.__mcgpu.frames = 12; ok(hf(W, con) === 2, 'after a present: plain error count (startupHealthy unchanged)');
W.__mcgpu.lost = true; ok(hf(W, con) === -1, 'device lost -> -1');
W.__mcgpu.lost = false; W.__mcgpu.frames = 400; hf(W, con); W.__mcgpu.errors = 5; ok(hf(W, con) === 5, 'after 300 GPU frames: unchanged behaviour (errors count)');
console.log('RESULT', pass, 'pass', fail, 'fail'); process.exit(fail ? 1 : 0);
