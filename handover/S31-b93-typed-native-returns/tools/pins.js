// S31: write the installed source text of each native recipe 610 pins (real translator + b93-31 bridge) to tools\pins610.json.
// usage: KiroCrew.exe tools/pins.js <translator.js>
'use strict';
const fs = require('fs'), path = require('path');
const S = path.join(__dirname, '..');
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
const REAL = !!process.env.S31_REAL; if (REAL) for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(fs.readFileSync(path.join(S, '..', 'S26-b93-lucene-bg-compiled', 'scratch', j))), { runtime: rt });
const K = REAL ? ['java/util/LinkedHashMap.values()Ljava/util/Collection;', 'java/util/LinkedHashMap$LinkedValues.iterator()Ljava/util/Iterator;', 'java/util/LinkedHashMap$LinkedValueIterator.hasNext()Z', 'java/util/LinkedHashMap$LinkedValueIterator.next()Ljava/lang/Object;'] : ['java/util/LinkedHashMap.values()Ljava/util/Collection;', 'java/util/ArrayList.iterator()Ljava/util/Iterator;',
  'java/util/Iterator.hasNext()Z', 'java/util/Iterator.next()Ljava/lang/Object;'];
const out = {};
for (const k of K) {
  const i = k.indexOf('.'), j = k.indexOf('('); const C = rt._resolveClassNoInit(k.slice(0, i));
  const f = C && rt._lookupMethodHierarchy(C, k.slice(i + 1, j), k.slice(j), true);
  if (!C || !C.isNative || !f || !f.fn || f.fn.__isCompiled || f.fn.__waits || (f.owner && f.owner.name) !== k.slice(0, i)) throw new Error('unexpected ' + k);
  out[k] = Function.prototype.toString.call(f.fn);
}
const W = rt.__bridgeCtx;
console.log('ctx', typeof W, 'getProto', String(W.getProto).slice(0, 600));
fs.writeFileSync(path.join(S, 'tools', REAL ? 'pins610-real.json' : 'pins610.json'), JSON.stringify(out, null, 1));
console.log(JSON.stringify(out, null, 1));
