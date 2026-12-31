"""S17 recipe 500: one JS stack capture per engine (TeaVM wasm) Java exception instead of three.
Before: takeStackTrace (Throwable.fillInStackTrace) captures new Error (kept for the Java stack trace); decorateException builds
TeaVM's JS-side Error F at once (a 2nd Error object; V8 captures its stack too); the translator's X() gives the caught throwable a
3rd new Error (_jsError, only read by Webcraft's mod-culprit hint). After: decorateException keeps takeStackTrace's Error in a WeakMap
and F is built the first time JS asks for it (rethrow to JS, getJSException), with that same throw-point Error, so its .stack is
the same text as before. X() uses the same Error for _jsError. The exception is still thrown, caught and its Java trace is unchanged.
Writes S17\\recipes\\500-S17-one-stack-capture-per-exception.json; anchors checked x1 in b93-25-lithium's runtime.js / js_translator.js."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze'
tr = open(os.path.join(S, 'src', 'jvm_js_translator.js'), encoding='utf-8').read()
rt = open(os.path.join(S, 'src', 'all_runtime'), encoding='utf-8').read()
R = []
a = 'decorateException(e){var __s=null!=e&&o.__s6p===e?o.__s6e:null;o.__s6p=o.__s6e=null,new F(o,e,__s)}'
r = ('decorateException(e){var __s=null!=e&&o.__s6p===e?o.__s6e:null;o.__s6p=o.__s6e=null;'
     # S17: keep the throw-point Error; build F when JS first asks (b(), getJSException). No saved Error -> F at once as before.
     'if(null!=__s)try{(o.__s17E||(o.__s17E=globalThis.__webcraftJavaThrowStack=new WeakMap)).set(e,__s);'
     'o.__s17n=(o.__s17n||0)+1;1===o.__s17n&&console.info("[S17] engine exceptions: one stack capture per exception (the throw-point stack is kept and the JS Error is built when JS first asks for it)");return}catch(q){}'
     'new F(o,e,__s)}')
R.append(dict(id='S17-500a-lazy-js-error', target='js_all:runtime.js', anchor=a, replacement=r, src=rt))
a = 'void 0===(r=n(t))?new F(a,t):r'
R.append(dict(id='S17-500b-rethrow-uses-throw-stack', target='js_all:runtime.js', anchor=a,
              replacement='void 0===(r=n(t))?new F(a,t,a.__s17E&&a.__s17E.get(t)):r', src=rt))
a = 'getJSException:e=>(0,a.exports["teavm.getJsException"])(e),'
R.append(dict(id='S17-500c-getjsexception-builds-lazy', target='js_all:runtime.js', anchor=a,
              replacement='getJSException:e=>{var r=(0,a.exports["teavm.getJsException"])(e);return void 0===r&&null!=e&&a.__s17E&&a.__s17E.has(e)?new F(a,e,a.__s17E.get(e)):r},', src=rt))
a = 'function X(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?(m.onThrow&&m.onThrow(e),!(t=j.x_js(e.getArg(s,0)))||"object"!=typeof t||t.stack||t._jsError||(t._jsError=new Error),t)'
R.append(dict(id='S17-500d-x-reuses-throw-stack', target='jvm:js_translator.js', anchor=a,
              replacement=a.replace('(t._jsError=new Error)', '(t._jsError=(globalThis.__webcraftJavaThrowStack&&globalThis.__webcraftJavaThrowStack.get(e.getArg(s,0)))||new Error)'), src=tr))
for x in R:
    n = x.pop('src').count(x['anchor']); assert n == 1, (x['id'], n); print('ok x1', x['id'])
json.dump(R, open(os.path.join(S, 'recipes', '500-S17-one-stack-capture-per-exception.json'), 'w', encoding='utf-8'), indent=1)
