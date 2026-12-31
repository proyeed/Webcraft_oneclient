// S33 offline harness: runs S33Probe (ASM read/write + String.replace(char,char) over every name in each class)
// inside the real b93-32 Webcraft translator and bridge, under KiroCrew's Node.
// usage: KiroCrew.exe h633.js <translator.js> <out.txt> [mode 0|1] [maxClasses]
'use strict';
const fs = require('fs'), path = require('path');
const [trPath, outPath, mode, maxN] = process.argv.slice(2);
const S = path.join(__dirname, '..');
const T = require(path.resolve(trPath));
const B = require(process.env.S33_BRIDGE || path.join(S, '..', 'B32-b93-32-build', 'src', 'b32L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({});
if (process.env.S33_BRIDGE_FIRST) { try { B.install(rt, { side: 'client' }); } catch (e) { console.log('bridge install threw', String(e && e.stack || e).slice(0, 400)); } }
if (rt.nativeClasses && !process.env.S33_KEEP_ASM_FALLBACK) { let d = 0; for (const k of [...rt.nativeClasses.keys()]) if (k.startsWith('org/objectweb/asm/')) { rt.nativeClasses.delete(k); d++; } console.log('removed translator ASM fallback classes', d); }
for (const j of ['mixinrt.jar', 's33probe.jar']) {
  const r = T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S, 'probe', j))), { runtime: rt });
  console.log('loadJar', j, r && r.ok, r && r.classesLoaded, r && r.errors && r.errors.slice(0, 3));
}
if (!process.env.S33_BRIDGE_FIRST && !process.env.S33_NO_BRIDGE) { try { B.install(rt, { side: 'client' }); } catch (e) { console.log('bridge install threw', String(e && e.stack || e).slice(0, 400)); } }
const bin = fs.readFileSync(path.join(S, 'logs', 'corpus.bin'));
let n = bin.readUInt32LE(0), o = 4; const arr = [];
if (maxN) n = Math.min(n, +maxN);
for (let i = 0; i < n; i++) { const L = bin.readUInt32LE(o); o += 4; arr.push(bin.toString('latin1', o, o + L)); o += L; }
arr.__cls = '[Ljava/lang/String;';
let s33log = 0; const info = console.info; console.info = function (m) { if (String(m).indexOf('[S33]') >= 0) s33log++; return info.apply(console, arguments); };
const t1 = process.hrtime.bigint();
let out = '', tot = 0; const BS = +(process.env.S33_BATCH || 100);
for (let b = 0; b < arr.length; b += BS) { const part = arr.slice(b, b + BS); part.__cls = '[Ljava/lang/String;'; const r = String(rt.invokeStatic('S33Probe', 'run', '([Ljava/lang/String;I)Ljava/lang/String;', [part, +(mode || 0)])); const k = r.lastIndexOf('total replace calls '); tot += +r.slice(k + 20).trim(); out += r.slice(0, k); }
out += 'total replace calls ' + tot + '\n';
const ms = Number(process.hrtime.bigint() - t1) / 1e6;
fs.writeFileSync(outPath, String(out));
const lines = String(out).split('\n');
console.log(JSON.stringify({ translator: path.basename(path.dirname(path.resolve(trPath))) + '/' + path.basename(trPath), classes: n, ms: Math.round(ms), lines: lines.length, errLines: lines.filter(l => l.startsWith('ERR')).length, s33log, memo: globalThis.__s33rm ? globalThis.__s33rm.size : null, last: lines[lines.length - 2] }));
