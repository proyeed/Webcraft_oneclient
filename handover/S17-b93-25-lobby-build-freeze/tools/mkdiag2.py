"""S17 diag v2 (measurement only): D1 fn map, plus time spent in takeStackTrace / decorateException / X and X's branches.
Writes S17\diag2\491-S17-diag2.json; every anchor checked x1 against b93-25-lithium."""
import json, os
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze'
tr = open(os.path.join(S, 'src', 'jvm_js_translator.js'), encoding='utf-8').read()
rt = open(os.path.join(S, 'src', 'all_runtime'), encoding='utf-8').read()
G = 'globalThis.__s17q||(globalThis.__s17q={})'
R = [dict(id='S17-D1-expose-fn-map', target='jvm:js_translator.js', anchor='Ln=new Map,kt="bg__fiber";',
          replacement='Ln=globalThis.__s17Ln=new Map,kt="bg__fiber";', src=tr)]
a2 = 'function X(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?(m.onThrow&&m.onThrow(e),!(t=j.x_js(e.getArg(s,0)))||"object"!=typeof t||t.stack||t._jsError||(t._jsError=new Error),t)'
r2 = ('function X(e){var __q=' + G + ',__t0=performance.now();try{return X0(e)}finally{__q.X=(__q.X||0)+performance.now()-__t0;__q.Xn=(__q.Xn||0)+1}}'
      'function X0(e){var t;return e instanceof WebAssembly.Exception&&e.is(s)?(m.onThrow&&m.onThrow(e),(function(){var q=' + G + ',a=performance.now();t=j.x_js(e.getArg(s,0));q.xjs=(q.xjs||0)+performance.now()-a;'
      'q["t_"+(t instanceof Error?"Error":typeof t)]=(q["t_"+(t instanceof Error?"Error":typeof t)]||0)+1;if(t&&"object"==typeof t){a=performance.now();var h=t.stack;q.stk=(q.stk||0)+performance.now()-a;'
      'if(!h&&!t._jsError){a=performance.now();t._jsError=new Error;q.ne=(q.ne||0)+performance.now()-a;q.nen=(q.nen||0)+1}}})(),t)')
R.append(dict(id='S17-D2b-time-X', target='jvm:js_translator.js', anchor=a2, replacement=r2, src=tr))
a3 = 'takeStackTrace(__J){var __E=new Error;'
R.append(dict(id='S17-D3b-time-takeStackTrace', target='js_all:runtime.js', anchor=a3,
              replacement='takeStackTrace(__J){var __q=' + G + ',__a=performance.now();var __E=new Error;__q.T=(__q.T||0)+performance.now()-__a;__q.Tn=(__q.Tn||0)+1;__q.lim=Error.stackTraceLimit;', src=rt))
a4 = 'decorateException(e){var __s=null!=e&&o.__s6p===e?o.__s6e:null;o.__s6p=o.__s6e=null,new F(o,e,__s)}'
R.append(dict(id='S17-D4b-time-decorate', target='js_all:runtime.js', anchor=a4,
              replacement='decorateException(e){var __q=' + G + ',__a=performance.now();var __s=null!=e&&o.__s6p===e?o.__s6e:null;o.__s6p=o.__s6e=null,new F(o,e,__s);__q.D=(__q.D||0)+performance.now()-__a;__q.Dn=(__q.Dn||0)+1;null==__s&&(__q.Dfull=(__q.Dfull||0)+1)}', src=rt))
for r in R:
    n = r.pop('src').count(r['anchor']); assert n == 1, (r['id'], n); print('ok x1', r['id'])
os.makedirs(os.path.join(S, 'diag2'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'diag2', '491-S17-diag2.json'), 'w', encoding='utf-8'), indent=1)
