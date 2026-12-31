// S26 offline harness: runs SmartSearch's analyzer chain (S26Probe) inside the real Webcraft translator + bridge
// (dumped from the b93-30 page, or the same text with recipe 570 applied) under KiroCrew's Node.
// usage: KiroCrew.exe tools/h570.js <translator.js> <mode main|bg> <docs.txt> <out.txt> [probeMode 0|1] [maxDocs]
'use strict';
const fs = require('fs'), path = require('path');
const [trPath, mode, docsPath, outPath, pm, maxDocs] = process.argv.slice(2);
const S = 'C:/Users/JJ/.kiro/crew/workspace/webcraft-goal/handover/S26-b93-lucene-bg-compiled';
const T = require(path.resolve(trPath));
const B = require(path.resolve(process.env.S27_BRIDGE));
const rt = T.createRuntime({});
try { B.install(rt, { side: 'client' }); } catch (e) { console.log('bridge install threw', String(e && e.stack || e).slice(0, 400)); }
const t0 = Date.now();
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar', 's26probe.jar']) {
  const r = T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S, 'scratch', j))), { runtime: rt });
  console.log('loadJar', j, r && r.ok, r && r.classesLoaded, r && r.errors && r.errors.slice(0, 3));
}
let docs = fs.readFileSync(docsPath, 'utf8').split(/\r?\n/).filter((l, i, a) => i < a.length - 1 || l).map(l => l.replace(/\\n/g, '\n'));
if (maxDocs) docs = docs.slice(0, +maxDocs);
const arr = docs.slice(); arr.__cls = '[Ljava/lang/String;';
const P = 'S26Probe';
// counters: compiled calls made from background frames (S3 leaves + compiled callees), and interpreter ops
let bgCompiled = 0; const cf = rt._callFound; const byM = new Map(); let ys = 0; const yS = rt._bgYieldSleep; rt._bgYieldSleep = function () { ys++; return yS.apply(this, arguments); };
rt._callFound = function (n, y, I, d) { if (this._bgActiveFiber && this._bgNativeDepth === 0 && n && n.fn && n.fn.__isCompiled) { bgCompiled++; const k = (n.owner && n.owner.name || '?').split('/').pop() + '.' + (n.fn.__methodDef && n.fn.__methodDef.name); byM.set(k, (byM.get(k) || 0) + 1); } return cf.apply(this, arguments); };
const warn = console.warn; let viol = 0; console.warn = function (m) { if (String(m).indexOf('[S3-leaf]') >= 0) viol++; return warn.apply(console, arguments); };
let out, ops = 0, steps = 0; const SAMPLE = !!process.env.S26_SAMPLE; const top = new Map();
globalThis.__s26dbg = !!process.env.S26_DBG; const t1 = Date.now();
if (mode === 'main') {
  out = rt.invokeStatic(P, 'run', '([Ljava/lang/String;I)Ljava/lang/String;', [arr, +(pm || 0)]);
} else {
  rt.putStatic(P, 'IN', '[Ljava/lang/String;', arr);
  rt.putStatic(P, 'MODE', 'I', +(pm || 0));
  rt.invokeStatic(P, 'startBg', '()V', []);
  const lim = Date.now() + 1800e3;
  while (Date.now() < lim) {
    const v = rt.getStatic(P, 'OUT', 'Ljava/lang/String;');
    if (v != null) { out = v; break; }
    if (!rt.hasBackgroundWork()) { rt._bgVirtualNowMs = (rt._bgVirtualNowMs || 0) + 5; }
    ops += rt.stepBackgroundThreads(SAMPLE ? 1 : 50) | 0; steps++;
    if (SAMPLE) { const f = rt._bgThreads.find(x => x && !x.done && x.threadObj && x.threadObj._name === 's26-bg'); const fr = f && f.frames[f.frames.length - 1]; if (fr) { const k = (fr.cls && fr.cls.name || '?').split('/').pop() + '.' + (fr.method && fr.method.name || fr.m && fr.m.name || '?'); top.set(k, (top.get(k) || 0) + 1); } }
  }
}
const ms = Date.now() - t1;
out = String(out);
fs.writeFileSync(outPath, out);
const s570 = (fs.readFileSync(path.resolve(trPath), 'utf8').match(/__s26/g) || []).length;
console.log(JSON.stringify({ tr: path.basename(trPath), s570marks: s570, mode, probeMode: +(pm || 0), docs: docs.length, ms, loadMs: t1 - t0, steps, opsReturned: ops, bgCompiledCalls: bgCompiled, s3Violations: viol, outBytes: out.length, yieldSleeps: ys, topCompiled: [...byM].sort((a, b) => b[1] - a[1]).slice(0, 12), topSampled: [...top].sort((a, b) => b[1] - a[1]).slice(0, 15), head: out.slice(0, 60) }));
