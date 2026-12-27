r"""Generate S13 recipes: 295 (recipes\, main-thread wait log) and 296 (recipes-hold\, MIN_PRIORITY threads yield during main-thread waits).
Both target jvm:js_translator.js. Anchors checked against an extracted b93 translator given as argv[1] (optional)."""
import json, os, sys
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S13-long-calls'
OL = 'function Ol(e){if(!U._bgActiveFiber&&!U._bgSteppingFromMain&&U.hasBackgroundWork()){U._bgSteppingFromMain=!0;try{U.stepBackgroundThreads(e)}finally{U._bgSteppingFromMain=!1}}}'
HELP = r'''function __s13mk(){var g=globalThis;if(g.__s13)return g.__s13;var P=function(){return performance.now()},S={ep:null,last:0,pend:0,on:!0,n:0,
acc:function(h,ms){var E=S.ep;if(!E)return;var o=h&&h.threadObj,k=String(o&&o._name||"thread")+(o&&1===o._priority?" (priority 1)":"");E.f.set(k,(E.f.get(k)||0)+ms)},
flush:function(){var E=S.ep;S.ep=null;if(!E||!S.on)return;var d=S.last-E.t0;if(d<1e3)return;S.n++;var top=Array.from(E.f.entries()).sort(function(a,b){return b[1]-a[1]}).slice(0,6).map(function(x){return x[0]+" "+(x[1]/1e3).toFixed(1)+" s"}).join(", ");
console.info("[S13] main thread waited "+(d/1e3).toFixed(1)+" s from "+(E.t0/1e3).toFixed(1)+" s ("+E.calls+" wait steps, "+(E.step/1e3).toFixed(1)+" s of it running background threads"+(E.held?", priority-1 threads held back "+E.held+" time(s)":"")+"); main thread is waiting in: "+(E.stack||"?")+"; background threads that ran: "+(top||"none"));
300<=S.n&&(S.on=!1,console.info("[S13] 300 long waits logged; no more [S13] lines"))},
w0:function(t){var E=S.ep;if(E&&t-S.last>50)S.flush(),E=null;if(!E){E=S.ep={t0:t,step:0,calls:0,f:new Map,stack:null,held:0};S.pend||(S.pend=1,setTimeout(function(){S.pend=0;S.flush()},0))}E.calls++},
w1:function(t0,st){var E=S.ep,t=P();if(!E)return;E.step+=t-t0;S.last=t;if(!E.stack&&1e3<t-E.t0)try{E.stack=st()}catch(x){E.stack="?"}}};return g.__s13=S}
function __s13st(){return tu(16).map(function(f){return f._className+"."+f._methodName}).filter(function(n,i,a){return 0===i||n!==a[i-1]}).slice(0,10).join(" < ")}
'''
OL2 = 'function Ol(e){if(!U._bgActiveFiber&&!U._bgSteppingFromMain&&U.hasBackgroundWork()){var __G=globalThis.__s13||__s13mk(),__t0=performance.now();__G.w0(__t0);U._bgSteppingFromMain=!0;U.__s13w=1;try{U.stepBackgroundThreads(e)}finally{U._bgSteppingFromMain=!1;U.__s13w=0;__G.w1(__t0,__s13st)}}}'
ACC = 's+=Sa(this,h,f,l),d++,h._bgUse+=Sn()-g0+.01,'
ACC2 = 's+=Sa(this,h,f,l),d++,this.__s13w&&globalThis.__s13&&globalThis.__s13.acc(h,Sn()-g0),h._bgUse+=Sn()-g0+.01,'
SORT = 'q.sort((x,y)=>x._bgUse-y._bgUse);'
PRIO = r'''this.__s13w&&(q=((q,G)=>{var lo=[],hi=[],now=Sn(),i,h,o;for(i=0;i<q.length;i++){h=q[i];o=h.threadObj;(o&&1===o._priority?lo:hi).push(h)}if(!lo.length)return q;if(!hi.length){for(i=0;i<lo.length;i++)lo[i]._s13hold=0;return q}for(i=0;i<lo.length;i++){h=lo[i];h._s13hold||(h._s13hold=now);20<=now-h._s13hold?(h._s13hold=0,hi.push(h)):G&&G.ep&&G.ep.held++}return hi})(q,globalThis.__s13));'''
r295 = [
    {"id": "S13-295-main-wait-log", "target": "jvm:js_translator.js", "anchor": OL, "replacement": HELP + OL2},
    {"id": "S13-295-main-wait-per-thread", "target": "jvm:js_translator.js", "anchor": ACC, "replacement": ACC2},
]
r296 = [{"id": "S13-296-min-priority-yields-in-main-waits", "target": "jvm:js_translator.js", "anchor": SORT, "replacement": PRIO + SORT}]
for d, name, r in [('recipes', '295-S13-main-thread-wait-log.json', r295), ('recipes-hold', '296-S13-min-priority-threads-yield.json', r296)]:
    os.makedirs(os.path.join(H, d), exist_ok=True); p = os.path.join(H, d, name)
    with open(p, 'w', encoding='utf-8', newline='\n') as f: json.dump(r, f, indent=1, ensure_ascii=True)
    print(p, os.path.getsize(p))
if len(sys.argv) > 1:
    s = open(sys.argv[1], encoding='utf-8').read()
    for e in r295 + r296: print(e['id'], 'anchor count:', s.count(e['anchor']))
    print('__s13 already present:', s.count('__s13'))
