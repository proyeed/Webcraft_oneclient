// S27 offline harness (from S26 h570.js): runs S27Probe inside the real Webcraft translator + bridge under KiroCrew's Node.
// usage: KiroCrew.exe tools/h580.js <translator.js> <bridge.js> <main|bg> <out.txt>
'use strict';
const fs = require('fs'), path = require('path');
const [trPath, brPath, mode, outPath] = process.argv.slice(2);
const S = path.join(__dirname, '..');
const T = require(path.resolve(trPath));
const B = require(path.resolve(brPath));
const rt = T.createRuntime({});
try { B.install(rt, { side: 'client' }); } catch (e) { console.log('bridge install threw', String(e && e.stack || e).slice(0, 400)); }
for (const j of ['lucene-core-10.5.0.jar', 's27probe.jar']) {
  const r = T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S, 'scratch', j))), { runtime: rt });
  console.log('loadJar', j, r && r.ok, r && r.classesLoaded, r && r.errors && r.errors.slice(0, 3));
}
const P = 'S27Probe';
let out, ops = 0; const t1 = Date.now();
if (mode === 'main') {
  out = rt.invokeStatic(P, 'probe', '()Ljava/lang/String;', []);
} else {
  rt.invokeStatic(P, 'startBg', '()V', []);
  const lim = Date.now() + 600e3;
  while (Date.now() < lim) {
    const v = rt.getStatic(P, 'OUT', 'Ljava/lang/String;');
    if (v != null) { out = v; break; }
    if (!rt.hasBackgroundWork()) { rt._bgVirtualNowMs = (rt._bgVirtualNowMs || 0) + 5; }
    ops += rt.stepBackgroundThreads(50) | 0;
  }
}
out = String(out);
fs.writeFileSync(outPath, out);
console.log(JSON.stringify({ tr: path.basename(trPath), s580marks: (fs.readFileSync(path.resolve(trPath), 'utf8').match(/_s27/g) || []).length, mode, ms: Date.now() - t1, ops, outBytes: out.length, lines: out.split('\n').length - 1 }));

