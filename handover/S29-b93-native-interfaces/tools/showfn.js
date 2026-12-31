// S29 diagnosis: print the compiled JS of given methods (after one bg run of a short doc so classes are linked).
// usage: KiroCrew.exe tools/showfn.js <translator.js> Class.method [Class.method ...]
'use strict';
const fs = require('fs'), path = require('path');
const S = path.join(__dirname, '..'), S26 = path.join(S, '..', 'S26-b93-lucene-bg-compiled'), S28 = path.join(S, '..', 'S28-b93-tokenizer-bound');
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 's28L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S26, 'scratch', j))), { runtime: rt });
T.loadJar('s28probe.jar', new Uint8Array(fs.readFileSync(path.join(S28, 'scratch', 's28probe.jar'))), { runtime: rt });
const arr = ['Hello world foo-bar 123 WiFi café']; arr.__cls = '[Ljava/lang/String;';
console.log(String(rt.invokeStatic('S28Probe', 'run', '([Ljava/lang/String;I)Ljava/lang/String;', [arr, 0])).slice(0, 200));
for (const a of process.argv.slice(3)) {
  const [cn, mn] = a.split('.'); const C = rt._resolveClassNoInit(cn.replace(/\./g, '/').replace(/:/g, '.'));
  if (!C) { console.log('no class', cn); continue; }
  for (const m of (C.parsed && C.parsed.methods || []).filter(x => x.name === mn)) {
    const f = rt._lookupMethodHierarchy(C, m.name, m.descriptor, true);
    console.log('=====', C.name, m.name, m.descriptor, f && f.fn && f.fn.__isCompiled);
    console.log(f && f.fn ? String(f.fn).slice(0, 4000) : 'no fn');
  }
}
