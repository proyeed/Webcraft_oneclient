"""S17 diag recipes (measurement only, never for a shipped build): expose the jvm__N -> method map, count engine exceptions by class
with sample stacks, count takeStackTrace calls. Writes S17\diag\490-S17-diag.json and checks every anchor is x1 in b93-25-lithium."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze'
tr = open(os.path.join(S, 'src', 'jvm_js_translator.js'), encoding='utf-8').read()
rt = open(os.path.join(S, 'src', 'all_runtime'), encoding='utf-8').read()
R = []
a1 = 'Ln=new Map,kt="bg__fiber";'
R.append(dict(id='S17-D1-expose-fn-map', target='jvm:js_translator.js', anchor=a1, replacement='Ln=globalThis.__s17Ln=new Map,kt="bg__fiber";', src=tr))
a2 = 'function X(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?(m.onThrow&&m.onThrow(e),!(t=j.x_js(e.getArg(s,0)))||"object"!=typeof t||t.stack||t._jsError||(t._jsError=new Error),t)'
r2 = ('function __s17X(t,w){try{var c=globalThis.__s17c||(globalThis.__s17c={}),k=(t&&t.__cls||"?")+"|"+w,o=c[k]||(c[k]={n:0,s:[]});o.n++;'
      'if(o.s.length<3){var L=Error.stackTraceLimit;Error.stackTraceLimit=60;var m=String((new Error).stack).match(/\\bjvm__\\d+\\b/g)||[];Error.stackTraceLimit=L;'
      'var dm="";try{dm=String(t.detailMessage||(t.getMessage&&t.getMessage())||"")}catch(q){}'
      'o.s.push({msg:dm.slice(0,200),fr:m.slice(0,30).map(function(x){var r=Ln.get(x);return r?x+"="+r.clsName+"."+r.methodName+(r.modId?" ("+r.modId+")":""):x})})}}catch(e){}}'
      + a2[:-2] + '__s17X(t,"X"),t)')
R.append(dict(id='S17-D2-count-engine-exceptions', target='jvm:js_translator.js', anchor=a2, replacement=r2, src=tr))
a3 = 'takeStackTrace(__J){var __E=new Error;'
R.append(dict(id='S17-D3-count-takeStackTrace', target='js_all:runtime.js', anchor=a3, replacement='takeStackTrace(__J){globalThis.__s17T=(globalThis.__s17T||0)+1;var __E=new Error;', src=rt))
a4 = 'decorateException(e){var __s=null!=e&&o.__s6p===e?o.__s6e:null;'
R.append(dict(id='S17-D4-count-decorate', target='js_all:runtime.js', anchor=a4, replacement='decorateException(e){var __s=null!=e&&o.__s6p===e?o.__s6e:null;globalThis.__s17D=(globalThis.__s17D||0)+1;null==__s&&(globalThis.__s17Dfull=(globalThis.__s17Dfull||0)+1);', src=rt))
for r in R:
    n = r.pop('src').count(r['anchor']); assert n == 1, (r['id'], n); print('ok x1', r['id'])
os.makedirs(os.path.join(S, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'diag', '490-S17-diag.json'), 'w', encoding='utf-8'), indent=1)
