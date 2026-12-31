// S29 offline harness (copy of S28 h590.js: bridge from S29\src\s28L, probe jar/class from S29_PROBE/S29_PCLS). S28 offline harness (copy of S26 h570.js: probe S28Probe, bridge from S28\src\s26L, Lucene jars from S26\scratch): runs SmartSearch's analyzer chain (S26Probe) inside the real Webcraft translator + bridge
// (dumped from the b93-30 page, or the same text with recipe 570 applied) under KiroCrew's Node.
// usage: KiroCrew.exe tools/h570.js <translator.js> <mode main|bg> <docs.txt> <out.txt> [probeMode 0|1] [maxDocs]
'use strict';
const fs = require('fs'), path = require('path');
const [trPath, mode, docsPath, outPath, pm, maxDocs] = process.argv.slice(2);
const S = path.join(__dirname, '..');
const T = require(path.resolve(trPath));
const B = require(path.join(S, 'src', process.env.S29_SRC || 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({});
try { B.install(rt, { side: 'client' }); } catch (e) { console.log('bridge install threw', String(e && e.stack || e).slice(0, 400)); }
const t0 = Date.now();
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar', 's28probe.jar']) {
  const r = T.loadJar(j, new Uint8Array(fs.readFileSync(j === 's28probe.jar' ? (process.env.S29_PROBE || path.join(S, '..', 'S28-b93-tokenizer-bound', 'scratch', j)) : path.join(S, '..', 'S26-b93-lucene-bg-compiled', 'scratch', j))), { runtime: rt });
  console.log('loadJar', j, r && r.ok, r && r.classesLoaded, r && r.errors && r.errors.slice(0, 3));
}
let docs = fs.readFileSync(docsPath, 'utf8').split(/\r?\n/).filter((l, i, a) => i < a.length - 1 || l).map(l => l.replace(/\\n/g, '\n'));
if (maxDocs) docs = docs.slice(0, +maxDocs);
const arr = docs.slice(); arr.__cls = '[Ljava/lang/String;';
const P = process.env.S29_PCLS || 'S28Probe';
// counters: compiled calls made from background frames (S3 leaves + compiled callees), and interpreter ops
let bgCompiled = 0, s29c = 0; const s29M = new Map(); const cf = rt._callFound; const byM = new Map(); let ys = 0; const yS = rt._bgYieldSleep; rt._bgYieldSleep = function () { ys++; return yS.apply(this, arguments); };
if (!process.env.S30_LEAN) rt._callFound = function (n, y, I, d) { if (this._bgActiveFiber && this._bgNativeDepth === 0 && n && n.fn && n.fn.__isCompiled) { bgCompiled++; const k = (n.owner && n.owner.name || '?').split('/').pop() + '.' + (n.fn.__methodDef && n.fn.__methodDef.name); byM.set(k, (byM.get(k) || 0) + 1); const md = n.fn.__methodDef; if (md && md.__s29c && md.__s29c.E.some(e => e.ok) && this.__s29k === null) { s29c++; s29M.set(k, (s29M.get(k) || 0) + 1); } } return cf.apply(this, arguments); };
let s28log = 0; const info = console.info; console.info = function (m) { if (String(m).indexOf('[S28]') >= 0) s28log++; return info.apply(console, arguments); };
const warn = console.warn; let viol = 0; console.warn = function (m) { if (String(m).indexOf('[S3-leaf]') >= 0) viol++; return warn.apply(console, arguments); };
let out, ops = 0, steps = 0; const SAMPLE = !!process.env.S26_SAMPLE; const top = new Map();
if (+(pm || 0) === 6) { // S29 receiver kinds: JS objects with own function properties (interface __cls / no __cls / defined class + own props)
  const CSD = 'Ljava/lang/CharSequence;';
  const JS1 = { __cls: 'java/lang/CharSequence', length() { return 6; }, charAt(i) { return 97 + (i | 0); }, 'length()I'() { return 6; }, 'charAt(I)C'(i) { return 97 + (i | 0); } };
  const JS2 = { length() { return 5; }, charAt(i) { return 98 + (i | 0); } };
  rt.invokeStatic(P, 'mk', '()V', []);
  const MY = rt.getStatic(P, 'MY', 'L' + P + '$MyCS;');
  MY.charAt = function () { return 90; }; MY['charAt(I)C'] = function () { return 90; }; MY.length = function () { return 3; }; MY['length()I'] = function () { return 3; };
  rt.putStatic(P, 'JS1', CSD, JS1); rt.putStatic(P, 'JS2', CSD, JS2); rt.putStatic(P, 'JS3', CSD, MY);
}
let s29log = 0; { const inf = console.info; console.info = function (m) { if (String(m).indexOf('[S29]') >= 0) s29log++; return inf.apply(console, arguments); }; }
const __F = process.env.S30_FAST ? new Function('o', 'return %HasFastProperties(o)') : null;
function __fr(tag) { if (!__F) return; const __pr = {}; for (const n of ["ArraySpeciesProtector", "IsConcatSpreadableProtector", "MapIteratorProtector", "SetIteratorProtector", "ArrayIteratorProtector", "StringIteratorProtector", "NoElementsProtector", "TypedArraySpeciesProtector", "RegExpSpeciesProtector", "PromiseSpeciesProtector"]) { try { __pr[n] = new Function('return %' + n + '()')(); } catch (e) { __pr[n] = 'n/a'; } } console.log('S30PROT', tag, JSON.stringify(__pr)); const c = rt._resolveClassNoInit('org/apache/lucene/util/BytesRef'), c2 = rt._resolveClassNoInit('org/apache/lucene/util/AttributeSource'); const m = c2 && c2.methods ? (c2.methods instanceof Map ? [...c2.methods.values()][0] : Object.values(c2.methods)[0]) : null; console.log('S30FAST', tag, JSON.stringify({ rtFast: __F(rt), rtKeys: Object.keys(rt).length, clsFast: c ? __F(c) : null, clsKeys: c ? Object.keys(c).length : 0, cls2Fast: c2 ? __F(c2) : null, md: m ? __F(m) : null })); }
__fr('before');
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
    if (SAMPLE) { const f = rt._bgThreads.find(x => x && !x.done && x.threadObj && /-bg$/.test(String(x.threadObj._name))); const fr = f && f.frames[f.frames.length - 1]; if (fr) { const k = (fr.cls && fr.cls.name || '?').split('/').pop() + '.' + (fr.method && fr.method.name || fr.m && fr.m.name || '?'); top.set(k, (top.get(k) || 0) + 1); } }
  }
}
const ms = Date.now() - t1;
__fr('after');
if (globalThis.__s30v) { console.log('S30CHK rewalks', globalThis.__s30k | 0, 'versionChanges', globalThis.__s30v.length); for (const x of globalThis.__s30v.slice(-12)) console.log('S30CHK', JSON.stringify(x)); }
if (globalThis.__s30m) { const L = [...globalThis.__s30m].sort((x, y) => y[1] - x[1]); console.log('S30MISS total', L.reduce((s, x) => s + x[1], 0)); for (const x of L.slice(0, 25)) console.log('S30MISS', x[1], x[0]); }
if (globalThis.__s30) { const L = [...globalThis.__s30].map(([m, v]) => [m.__s30n, v.n, v.t, m.__s29c ? (m.__s29c.dead ? 'dead' : 'E' + m.__s29c.E.length + ':' + m.__s29c.E.map(e => (e.ok ? '+' : '-') + e.G.length).join('')) : 'none']).sort((x, y) => y[1] - x[1]); console.log('S30CNT total', L.reduce((s, x) => s + x[1], 0), 'true', L.reduce((s, x) => s + x[2], 0)); for (const x of L.slice(0, 40)) console.log('S30CNT', JSON.stringify(x)); }
out = String(out);
fs.writeFileSync(outPath, out);
const s570 = (fs.readFileSync(path.resolve(trPath), 'utf8').match(/__s28/g) || []).length; const ops2 = rt.__s29ops;
console.log(JSON.stringify({ tr: path.basename(trPath), s590marks: s570, mode, probeMode: +(pm || 0), docs: docs.length, ms, loadMs: t1 - t0, steps, opsReturned: ops, bgCompiledCalls: bgCompiled, s3Violations: viol, outBytes: out.length, yieldSleeps: ys, s28log, s29log, s29marks: (fs.readFileSync(path.resolve(trPath), 'utf8').match(/__s29/g) || []).length, s29Compiled: s29c, s29Top: [...s29M].sort((a, b) => b[1] - a[1]).slice(0, 8), gntCompiled: byM.get('StandardTokenizerImpl.getNextToken') || 0, topCompiled: [...byM].sort((a, b) => b[1] - a[1]).slice(0, 12), topSampled: [...top].sort((a, b) => b[1] - a[1]).slice(0, 15), head: out.slice(0, 60) }));
