// S31 audit (read only): print the installed body of a native method and, through V8's inspector [[Scopes]],
// the source of every closure variable its text names (recursively to depth D), so each pinned native's helpers are read
// exactly as installed by the real translator + bridge. usage: KiroCrew.exe tools/scopes.js <translator.js> D "Class.method(desc)" ...
'use strict';
const path = require('path'), inspector = require('inspector');
const S = path.join(__dirname, '..');
const T = require(path.resolve(process.argv[2])); const B = require(path.join(S, 'src', 'b31L', 'jvm_js_bridge.js'));
const rt = T.createRuntime({}); B.install(rt, { side: 'client' });
if (process.env.S31_JARS) for (const j of ['lucene-core-10.5.0.jar', 'lucene-analysis-common-10.5.0.jar']) T.loadJar(j, new Uint8Array(require('fs').readFileSync(path.join(S, '..', 'S26-b93-lucene-bg-compiled', 'scratch', j))), { runtime: rt });
const ses = new inspector.Session(); ses.connect();
function post(m, p) { let r, e; ses.post(m, p, (err, res) => { e = err; r = res; }); if (e) throw e; return r; }
globalThis.__q = null;
function oid(v) { globalThis.__q = v; return post('Runtime.evaluate', { expression: 'globalThis.__q' }).result; }
function src(o) { return post('Runtime.callFunctionOn', { functionDeclaration: 'function(){return Function.prototype.toString.call(this)}', objectId: o, returnByValue: true }).result.value; }
function scopes(o) {
  const p = post('Runtime.getProperties', { objectId: o, ownProperties: true });
  const sc = (p.internalProperties || []).find(x => x.name === '[[Scopes]]'); if (!sc) return [];
  const L = post('Runtime.getProperties', { objectId: sc.value.objectId, ownProperties: true }).result;
  const out = [];
  for (const s of L) { if (!s.value || !s.value.objectId) continue; const V = post('Runtime.getProperties', { objectId: s.value.objectId, ownProperties: true }).result; out.push({ name: s.name, vars: V }); }
  return out;
}
const D = +process.argv[3]; const done = new Set();
function walk(o, text, depth, ind) {
  if (depth > D) return;
  const ids = new Set((text.match(/[A-Za-z_$][\w$]*/g) || []));
  for (const sc of scopes(o)) {
    if (/Global/.test(sc.name)) continue;
    for (const v of sc.vars) {
      if (!ids.has(v.name)) continue; ids.delete(v.name);
      const val = v.value || {}; const key = sc.name + ':' + v.name + ':' + (val.objectId || val.value);
      if (val.type === 'function') {
        const s2 = src(val.objectId); const sig = v.name + '@' + sc.name;
        console.log(ind + '- ' + sig + ' = ' + s2.slice(0, +(process.env.N || 1200)));
        if (!done.has(s2)) { done.add(s2); walk(val.objectId, s2, depth + 1, ind + '  '); }
      } else console.log(ind + '- ' + v.name + '@' + sc.name + ' = ' + (val.type === 'object' ? '[object ' + (val.className || '') + ']' : JSON.stringify(val.value)));
    }
  }
}
for (const k of process.argv.slice(4)) {
  const i = k.indexOf('.'), j = k.indexOf('('); const cn = k.slice(0, i), mn = k.slice(i + 1, j), d = k.slice(j);
  const C = rt._resolveClassNoInit(cn); const f = C && rt._lookupMethodHierarchy(C, mn, d, true);
  console.log('=====', k, C ? (C.isNative ? 'native' : 'defined') : 'noclass', f && f.owner && f.owner.name, f && f.fn ? 'waits=' + f.fn.__waits : 'nofn', 'acc=' + (f && f.accessFlags));
  if (!f || !f.fn) continue;
  const o = oid(f.fn).objectId, s = src(o); console.log(s); walk(o, s, 1, '  ');
}
