// S28 diagnosis: runs one short document on a background thread with tr-590-dbg.js and prints the 590 site map of
// getNextToken/zzRefill, the bound-proof cache and every refused method.
'use strict';
const fs = require('fs'), path = require('path');
const S = path.join(__dirname, '..'), S26 = path.join(S, '..', 'S26-b93-lucene-bg-compiled');
globalThis.__s28why = [];
const T = require(path.join(S, 'scratch', 'tr-590-dbg.js')); const B = require(path.join(S, 'src', 's26L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S26, 'scratch', j))), { runtime: rt });
T.loadJar('s28probe.jar', new Uint8Array(fs.readFileSync(path.join(S, 'scratch', 's28probe.jar'))), { runtime: rt });
const C = rt._resolveClassNoInit('org/apache/lucene/analysis/standard/StandardTokenizerImpl');
for (const nm of ['getNextToken', 'zzRefill']) {
  const m = C.parsed.methods.find(x => x.name === nm); const I = globalThis.__s28Wt(m.code, C.cp).insns; const s = globalThis.__s28Sx(I, C.cp, m);
  console.log(nm, s === null ? 'NULL' : [...s].map((v, i) => v ? I[i].pc + ':' + v : '').filter(Boolean).join(' '));
}
const arr = [process.argv[2] || 'Hello world foo-bar 123']; arr.__cls = '[Ljava/lang/String;';
rt.putStatic('S28Probe', 'IN', '[Ljava/lang/String;', arr); rt.putStatic('S28Probe', 'MODE', 'I', +(process.argv[3] || 0)); rt.invokeStatic('S28Probe', 'startBg', '()V', []);
for (let k = 0; k < 5000 && rt.getStatic('S28Probe', 'OUT', 'Ljava/lang/String;') == null; k++) { if (!rt.hasBackgroundWork()) rt._bgVirtualNowMs = (rt._bgVirtualNowMs || 0) + 5; rt.stepBackgroundThreads(50); }
console.log(String(rt.getStatic('S28Probe', 'OUT', 'Ljava/lang/String;')).slice(0, 300));
const g = C.parsed.methods.find(x => x.name === 'getNextToken'); console.log('cache', g.__s28c && JSON.stringify({ v: g.__s28c.v, R: g.__s28c.R.name, ok: g.__s28c.ok }));
const seen = new Set; for (const w of globalThis.__s28why) { const k = JSON.stringify(w); if (!seen.has(k)) { seen.add(k); console.log(k); } }
