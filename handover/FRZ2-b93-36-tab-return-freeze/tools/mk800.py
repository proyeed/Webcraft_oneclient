# FRZ2: writes recipes/800-FRZ2-null-js-throw.json (runtime.js: a Java exception crossing into JS is never thrown as null,
# and the JS->Java rethrow treats a null/primitive JS throw as a plain JS value instead of trapping on `C in null`).
import json, sys
R = [
 dict(count=1, target='js_all:runtime.js', id='FRZ2-800a-rethrow-null-wrapper',
      anchor='void 0===(r=n(t))?new F(a,t,a.__s17E&&a.__s17E.get(t)):r',
      replacement='null==(r=n(t))?new F(a,t,a.__s17E&&a.__s17E.get(t)):r'),
 dict(count=1, target='js_all:runtime.js', id='FRZ2-800b-getjsexception-null',
      anchor='return void 0===r&&null!=e&&a.__s17E&&a.__s17E.has(e)?new F(a,e,a.__s17E.get(e)):r',
      replacement='return null==r&&null!=e&&a.__s17E&&a.__s17E.has(e)?new F(a,e,a.__s17E.get(e)):r'),
 dict(count=1, target='js_all:runtime.js', id='FRZ2-800c-rethrow-js-null-safe',
      anchor='(e=>C in e?e[C]:a.exports["teavm.js.wrapException"](e))(e)',
      replacement='(e=>null!=e&&("object"==typeof e||"function"==typeof e)&&C in e?e[C]:(null==e&&!globalThis.__frz2NullThrow&&(globalThis.__frz2NullThrow=1,console.warn("[FRZ2] a JS call threw "+e+" into Java; it is passed on as a JS exception value (was a TypeError trap)")),a.exports["teavm.js.wrapException"](e)))(e)'),
]
json.dump(R, open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('wrote', sys.argv[1], len(R))
