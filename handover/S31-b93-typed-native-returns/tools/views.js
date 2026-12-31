// S31 audit (read only): after the Lucene jars load, which classes and bodies do LinkedHashMap.values() / its iterator() /
// hasNext() / next() actually use? usage: KiroCrew.exe tools/views.js <translator.js>
'use strict';
const fs = require('fs'), path = require('path');
const S = path.join(__dirname, '..');
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
function body(cn, mn, d) { const C = rt._resolveClassNoInit(cn); const f = C && rt._lookupMethodHierarchy(C, mn, d, true); return [C ? (C.isNative ? 'native' : 'defined') : 'noclass', f && f.owner && f.owner.name, f && f.fn ? (f.fn.__isCompiled ? 'compiled' : Function.prototype.toString.call(f.fn).slice(0, 400)) : 'nofn']; }
console.log('before jars values', JSON.stringify(body('java/util/LinkedHashMap', 'values', '()Ljava/util/Collection;')));
for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S, '..', 'S26-b93-lucene-bg-compiled', 'scratch', j))), { runtime: rt });
console.log('after jars values', JSON.stringify(body('java/util/LinkedHashMap', 'values', '()Ljava/util/Collection;')));
const m = rt.newInstance ? rt.newInstance('java/util/LinkedHashMap', '()V', []) : null;
console.log('map', m && m.__cls, m && m._jk);
const v = rt.invokeVirtual(m, 'values', '()Ljava/util/Collection;', []);
console.log('view cls', v && v.__cls, 'proto has iterator', v && typeof v['iterator()Ljava/util/Iterator;']);
console.log('view iterator', JSON.stringify(body(v.__cls, 'iterator', '()Ljava/util/Iterator;')));
const it = rt.invokeInterface(v, 'java/util/Collection', 'iterator', '()Ljava/util/Iterator;', []);
console.log('iter cls', it && it.__cls);
console.log('hasNext', JSON.stringify(body(it.__cls, 'hasNext', '()Z')));
console.log('next', JSON.stringify(body(it.__cls, 'next', '()Ljava/lang/Object;')));
console.log('getClass', JSON.stringify(body('java/lang/Object', 'getClass', '()Ljava/lang/Class;')));
console.log('get', JSON.stringify(body('java/util/LinkedHashMap', 'get', '(Ljava/lang/Object;)Ljava/lang/Object;')));
