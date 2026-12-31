// S29 diagnosis: print the JS body of native methods (as installed by the real translator + bridge), so each
// whitelist entry in natives600.txt can be read. usage: KiroCrew.exe tools/natsrc.js <translator.js> "Class.method(desc)" ...
'use strict';
const path = require('path');
const S = path.join(__dirname, '..');
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
for (const k of process.argv.slice(3)) {
  const i = k.indexOf('.'), j = k.indexOf('('); const cn = k.slice(0, i), mn = k.slice(i + 1, j), d = k.slice(j);
  const C = rt._resolveClassNoInit(cn); const f = C && rt._lookupMethodHierarchy(C, mn, d, true);
  console.log('=====', k, C ? (C.isNative ? 'native' : 'defined') : 'noclass', f ? (f.fn ? (f.fn.__isCompiled ? 'compiled' : 'jsfn waits=' + f.fn.__waits) : 'nofn') : 'notfound', f && f.owner && f.owner.name);
  if (f && f.fn) console.log(String(f.fn).slice(0, +(process.env.N || 1500)));
}
