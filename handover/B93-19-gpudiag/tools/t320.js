// Offline test of recipe 320 (counters and m11/m00 maths) with fake WebGPU objects. argv[2] = built translator (optional).
const fs = require('fs');
const rec = JSON.parse(fs.readFileSync(__dirname + '/../recipes/320-B93-19-gpu-line.json', 'utf8'))[0];
let fails = 0; const ok = (c, m) => { console.log((c ? 'ok   ' : 'FAIL ') + m); if (!c) fails++; };
if (process.argv[2]) { const s = fs.readFileSync(process.argv[2], 'utf8'); ok(s.split(rec.replacement).length - 1 === 1, 'recipe 320 present x1 in the built translator'); }
const code = rec.replacement.slice(0, rec.replacement.length - rec.anchor.length);
function persp(fovy, aspect, n, f) { const t = 1 / Math.tan(fovy / 2), m = new Float32Array(16); m[0] = t / aspect; m[5] = t; m[10] = (f + n) / (n - f); m[11] = -1; m[14] = 2 * f * n / (n - f); m[15] = 0; return m; }
const logs = [], timers = [], raf = [];
class GPUQueue { writeBuffer(b, o, d) { this.w = (this.w || 0) + 1; return 'w'; } submit(c) { return 's'; } onSubmittedWorkDone() { return Promise.resolve(); } }
class GPUCommandEncoder { beginRenderPass(d) { return new GPURenderPassEncoder(); } }
class GPURenderPassEncoder { end() { return 'e'; } }
const canvas = { width: 1332, height: 911 };
let t = 0;
const g = { document: { getElementById: () => canvas, hidden: false }, performance: { now: () => t }, GPUQueue, GPUCommandEncoder, GPURenderPassEncoder, requestAnimationFrame: f => raf.push(f) };
new Function('globalThis', 'console', 'setInterval', 'clearInterval', code)(g, { info: m => logs.push(m) }, f => { timers.push(f); return 1; }, () => {});
const q = new GPUQueue(), enc = new GPUCommandEncoder();
ok(q.writeBuffer({}, 0, persp(1.2, 1332 / 911, 0.05, 512)) === 'w' && q.w === 1, 'writeBuffer passes through (same return, original called once)');
ok(logs[0] && /m11\/m00 = 1\.462/.test(logs[0]) && /same: no squish/.test(logs[0]), 'first matrix line, right aspect: ' + logs[0]);
q.writeBuffer({}, 0, persp(1.2, 300 / 911, 0.05, 512));
q.writeBuffer({}, 0, new Float32Array(16));           // not a perspective matrix
q.writeBuffer({}, 0, new Float32Array(64));           // 256 bytes: not a mat4 upload
const p = enc.beginRenderPass({ label: 'main level' }); t += 5; p.end();
const p2 = enc.beginRenderPass({ label: 'lobby scene' }); t += 2; p2.end();
ok(q.submit([]) === 's', 'submit passes through');
t += 10000;
return Promise.resolve().then(() => Promise.resolve()).then(() => {
  timers[0]();
  const L = logs.find(l => l.startsWith('[B93-19] gpu')) || '';
  ok(/backend WebGPU/.test(L) && /canvas aspect 1\.462/.test(L), 'line: backend and canvas aspect');
  ok(/projection uploads 2 \(aspects m11\/m00: 1\.462 x1, 0\.329 x1; 1 differ/.test(L), 'line: 2 projections, one squished (0.329 vs 1.462)');
  ok(/buffer writes 4/.test(L) && /submits 1/.test(L), 'line: counts');
  ok(/top passes by record time: main level 1x 5 ms; lobby scene 1x 2 ms/.test(L), 'line: passes ranked');
  console.log(L);
  // squished first matrix
  const logs2 = []; class Q2 { writeBuffer() { return 'w'; } submit() { return 's'; } onSubmittedWorkDone() { return Promise.resolve(); } } const g2 = Object.assign({}, g, { GPUQueue: Q2 });
  new Function('globalThis', 'console', 'setInterval', 'clearInterval', code)(Object.assign(g2, { __b9319: 0 }), { info: m => logs2.push(m) }, () => 1, () => {});
  new g2.GPUQueue().writeBuffer({}, 0, persp(1.2, 2.2, 0.05, 512));
  ok(logs2[0] && /DIFFERENT: the picture is squished by 1\.505/.test(logs2[0]), 'first-matrix line flags a squish: ' + logs2[0]);
  console.log(fails ? fails + ' FAILED' : 'ALL PASS');
});
