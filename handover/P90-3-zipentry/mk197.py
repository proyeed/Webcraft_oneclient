"""mk197.py <b90-2 js_translator.js> <out recipe json>: P90-3 recipe 197 (engine ZipFile zip view on every call path)."""
import sys, json
s = open(sys.argv[1], encoding='utf-8').read()
PRE = 'var zv=(globalThis.__webcraftZipView||(globalThis.__webcraftZipView='
POST = '))(t,n,i+a.d);if(zv)return wa.kind=2,wa.jsFn=zv,wa}'
assert s.count(PRE) == 1 and s.count(POST) == 1, (s.count(PRE), s.count(POST))
a = s.index(PRE); b = s.index(POST)
F = s[a + len(PRE):b]
assert F.startswith('function(t,n,sig){') and F.endswith('}'), F[:40]
# self-contained check: the factory must not read the resolver's locals r, a, i, wa, e, l
SR = '_stubReturn(e,t,a,n,r){if("<init>"!==a){var i="string"==typeof n?n:"()V",l=t+"."+a+i;if(this.strictLinkage)'
assert s.count(SR) == 1
GATE = ('if(null!=e&&"object"==typeof e&&void 0!==e.__e&&("java/util/zip/ZipFile"===e.__wcAs||"java/util/jar/JarFile"===e.__wcAs||'
        '"java/util/zip/ZipFile"===t||"java/util/jar/JarFile"===t)){var zv0=this._wcZipView(e,a+i);if(zv0){globalThis.__wcZipStubHit||'
        '(globalThis.__wcZipStubHit=1,console.info("[P90-197] engine ZipFile."+a+i+" for mods answered by the zip view (call path without an inline cache)"));'
        'return zv0.apply(e,r||[])}}')
rec = [
 {"id": "P90-197a-zipview-shared",
  "target": "jvm:js_translator.js",
  "anchor": PRE + F + POST,
  "replacement": "var zv=t._wcZipView(n,i+a.d);if(zv)return wa.kind=2,wa.jsFn=zv,wa}",
  "count": 1,
  "note": "P90-3: the zip view factory (B3 view + S4 140 getEntry/getInputStream + A12 191 entries) moves unchanged into the translator method _wcZipView (197b), so the inline-cache resolver and _stubReturn use one view. Text of the factory is byte-identical."},
 {"id": "P90-197b-stubreturn-zipview",
  "target": "jvm:js_translator.js",
  "anchor": SR,
  "replacement": "_wcZipView(n,sig){return(globalThis.__webcraftZipView||(globalThis.__webcraftZipView=" + F + "))(this,n,sig)}," + SR.replace('if(this.strictLinkage)', GATE + 'if(this.strictLinkage)'),
  "count": 1,
  "note": "P90-3 (b90-1 start failure): calls on an engine ZipFile/JarFile that do not go through the inline-cache resolver (interpreter invokevirtual, MethodHandle/lambda such as Quick Pack's ZipFile::getEntry in FilePackResourcesMixin.fastListResources, and t.invokeVirtual from the view's own entries()) reached _stubReturn, which logged 'The engine has no ...getEntry' and returned null; vanilla FilePackResources.listResources then threw 'Cannot invoke java/util/zip/ZipEntry.isDirectory()Z on null' and Minecraft construction failed. Now _stubReturn answers entries/stream/size/getEntry/getInputStream from the same zip view (archive central directory) before the lacks/stub path. getEntry follows the JDK: exact name, else name+'/' when the name has no trailing '/', else null."}
]
json.dump(rec, open(sys.argv[2], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('factory chars', len(F))
