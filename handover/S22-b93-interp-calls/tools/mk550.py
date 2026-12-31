"""S22 recipe 550: per-call-site cache of the resolved target for the background-thread interpreter's (Sa)
invokestatic (the invokespecial variant below is kept as text but not emitted, see the shortcut note). Old code, on every call:
  static : C = loadClass(owner); w = resolveMemberAlias(owner, name);
           n = _lookupMethodHierarchy(C, w, desc, false) || (w !== name ? _lookupMethodHierarchy(C, name, desc, false) : null)
           || (C native, not stub ? _shadowStaticMethod(...) : n)
  special: e = _resolveClassNoInit(owner); a = resolveMemberAlias(owner, name); ACC_SUPER adjust of e by the frame's class;
           n = _lookupMethodHierarchy(e, a, desc, true, null, null, true) || (a !== name ? ...(e, name, ...) : null)
_lookupMethodHierarchy memoizes its answer per class and per cache epoch H (C._scache / e._vcache, reset when the epoch
moves; ce() bumps H and the runtime's _cacheEpoch together). The site cache is stored only when the old code's answer
IS that memo entry (so the old code would return the same object again until the epoch moves), the class is fully
initialized (initState 2, so loadClass would not run <clinit>), the epoch did not move during the resolution and
invalidation is not deferred. A hit needs the same epoch, no deferral, initState still 2, the same memo object and (special)
the same calling class. Anything else runs the old code unchanged. <init> invokespecial is not cached.
Writes S22\\recipes\\550-S22-interp-call-site-cache.json; anchors checked x1 against the base dump (S22\\src\\base)."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S22-b93-interp-calls'
tr = open(os.path.join(S, 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8').read()
assert tr.count('__s22') == 0
LOG = ('globalThis.__s22l||(globalThis.__s22l=1,console.info("[S22] background interpreter: invokestatic '
       'reuses the resolved target per call site while the cache epoch and the class memo are unchanged"))')
# store predicate: sc = class memo, se = its epoch, e = epoch at start, k1/k2 = the keys the old lookups used
OK = ('function __s22ok(sc,se,e,k1,k2,two,n){if(!sc||se!==e)return!1;var m=sc[k1];return m===n||null===m&&two&&sc[k2]===n}')
a0 = 'function Sa(l,t,F,V){'
r0 = OK + a0
a1 = ('else if(S){var C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name);if(!(n=(n=l._lookupMethodHierarchy(C,w,L.descriptor,!1)'
      '||(w!==L.name?l._lookupMethodHierarchy(C,L.name,L.descriptor,!1):null))||!C.isNative||C.isStub?n:l._shadowStaticMethod(C,w,L.descriptor))){')
r1 = ('else if(S){var C,w,__z=L.__s22s,__ze=l._cacheEpoch;'
      'if(void 0!==__z&&__z.e===__ze&&!l._deferInvalidate&&2===__z.C.initState&&__z.C._scache===__z.sc)C=__z.C,w=__z.w,n=__z.n/*S22H1*/;'
      'else{C=l.loadClass(L.owner),w=l.resolveMemberAlias(L.owner,L.name);'
      'n=(n=l._lookupMethodHierarchy(C,w,L.descriptor,!1)||(w!==L.name?l._lookupMethodHierarchy(C,L.name,L.descriptor,!1):null))||!C.isNative||C.isStub?n:l._shadowStaticMethod(C,w,L.descriptor);'
      'n&&2===C.initState&&!l._deferInvalidate&&__ze===l._cacheEpoch&&__s22ok(C._scache,C._scacheEpoch,__ze,w+L.descriptor,L.name+L.descriptor,w!==L.name,n)'
      '&&(' + LOG + ',L.__s22s={e:__ze,C:C,w:w,n:n,sc:C._scache})/*S22M1*/}'
      'if(!n){')
a2 = 'else if(183===u){let e=l._resolveClassNoInit(L.owner),t,a=l.resolveMemberAlias(L.owner,L.name);if("<init>"===a?'
r2 = ('else if(183===u){let e,t,a,__z=L.__s22p,__ze=l._cacheEpoch;'
      'if(void 0!==__z&&__z.e===__ze&&__z.k===s.cls&&!l._deferInvalidate&&__z.E._vcache===__z.vc)e=__z.E,a=__z.a,n=__z.n/*S22H2*/;'
      'else if(e=l._resolveClassNoInit(L.owner),a=l.resolveMemberAlias(L.owner,L.name),"<init>"===a?')
a3 = ('n=l._lookupMethodHierarchy(e,a,L.descriptor,!0,null,null,!0)||(a!==L.name?l._lookupMethodHierarchy(e,L.name,L.descriptor,!0,null,null,!0):null)),!n&&!i){')
r3 = ('n=l._lookupMethodHierarchy(e,a,L.descriptor,!0,null,null,!0)||(a!==L.name?l._lookupMethodHierarchy(e,L.name,L.descriptor,!0,null,null,!0):null),'
      'n&&!l._deferInvalidate&&__ze===l._cacheEpoch&&__s22ok(e._vcache,e._vcacheEpoch,__ze,a+L.descriptor,L.name+L.descriptor,a!==L.name,n)'
      '&&(L.__s22p={e:__ze,k:s.cls,E:e,a:a,n:n,vc:e._vcache})/*S22M2*/),!n&&!i){')
R = []
# shortcut: the invokespecial entries (a2/a3) are left out: diag run s22D1 saw 1,097,389 background invokespecial calls and
# 0 cacheable ones (javac 11+ emits invokevirtual for private methods, so these are <init>, whose lookup is not memoized).
# Upgrade only with a memo for _getCompiledOrNativeMethod's <init> answer and its own diag.
for a, r, nm in [(a0, r0, 'S22-550a-site-ok-fn'), (a1, r1, 'S22-550b-static-site')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
# a2 and a3 must be inside one block, a3 after a2, nothing else of the special path between them uses e/a/t differently
p2, p3 = tr.index(a2), tr.index(a3); assert 0 < p3 - p2 < 1200, p3 - p2
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
out = os.path.join(S, 'recipes', '550-S22-interp-call-site-cache.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
# apply offline for a syntax/shape check
t2 = tr
for x in R: t2 = t2.replace(x['anchor'], x['replacement'], 1)
open(os.path.join(S, 'scratch', 'translator-550.js'), 'w', encoding='utf-8').write(t2)
print('ok x1', [x['id'] for x in R], 'span a2-a3', p3 - p2)
