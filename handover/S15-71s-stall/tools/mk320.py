"""S15: writes recipes\\320-S15-long-task-culprit.json (target jvm:js_translator.js, b93-15 anchors, each x1).

What it adds (log only; no mod work is skipped, reordered or capped):
- Every loop-watchdog check (H.stepTrip) that runs on a realm's main thread (not inside a background fiber) feeds
  __s15.trip(meta). The first check of a browser task starts a clock; a microtask (queueMicrotask) ends it right after
  that task's script returns, so "one task" = one requestAnimationFrame / MessageChannel / timer callback.
- At 5, 15, 30, 60 and 120 s into one task it prints the looping method (stepTrip's own meta: class.method, mod id)
  and the main thread's Java stack (the translator's StackWalker mapper tu()).
- When a task of 5 s or more ends: total, time per looping method (time between loop checks, given to the method
  whose loop made the check), background-thread time stepped from those checks, and how far the sleepers' virtual
  clock was moved ahead by stepTrip (that is what lets mod delay() loops fire many times inside one task).
"""
import json
from pathlib import Path

S15 = Path(__file__).resolve().parents[1]
OUT = S15 / 'recipes' / '320-S15-long-task-culprit.json'

HELPERS = (
    'function __s15mk(){var g=globalThis;if(g.__s15)return g.__s15;'
    'var W="undefined"==typeof window?" [worker]":"",'
    'S={on:!0,n:0,T:null,M:[5e3,15e3,30e3,60e3,12e4],'
    'f:function(x){return(x/1e3).toFixed(1)+" s"},'
    'k:function(a){if(!a)return"?";if(a.__s15k)return a.__s15k;'
    'var k=String(a.cls).replace(/\\//g,".")+"."+a.m+(a.modId?" (mod "+a.modId+")":"");try{a.__s15k=k}catch(x){}return k},\n'
    'trip:function(a){var t=performance.now(),T=S.T;'
    'if(!T){T=S.T={t0:t,last:t,m:new Map,bg:0,adv:0,trips:0,i:0};try{queueMicrotask(S.end)}catch(x){Promise.resolve().then(S.end)}}'
    'var key=S.k(a);T.m.set(key,(T.m.get(key)||0)+(t-T.last));T.last=t;T.trips++;'
    'var el=t-T.t0;if(S.on&&T.i<S.M.length&&el>=S.M[T.i]){for(;T.i<S.M.length&&el>=S.M[T.i];)T.i++;var st;try{st=__s15st()}catch(x){st="?"}'
    'S.n++;console.info("[S15]"+W+" one browser task has run "+S.f(el)+" (from "+S.f(T.t0)+" after page open); looping now in "+key'
    '+"; main-thread Java stack: "+(st||"?")+"; so far: background threads "+S.f(T.bg)+", sleepers\' clock moved ahead "+S.f(T.adv))}},\n'
    'end:function(){var T=S.T;S.T=null;if(!T||!S.on)return;var d=T.last-T.t0;if(d<5e3)return;'
    'var top=Array.from(T.m.entries()).sort(function(x,y){return y[1]-x[1]}).slice(0,8).map(function(x){return x[0]+" "+S.f(x[1])}).join(", ");'
    'S.n++;console.info("[S15]"+W+" long browser task: at least "+S.f(d)+" from "+S.f(T.t0)+" after page open ("+T.trips+" loop checks; background threads "+S.f(T.bg)'
    '+"; sleepers\' clock moved ahead "+S.f(T.adv)+"); time by looping method: "+(top||"none"));'
    '200<=S.n&&(S.on=!1,console.info("[S15] 200 lines logged; no more [S15] lines"))}};return g.__s15=S}\n'
    'function __s15st(){return tu(24).map(function(f){return f._className+"."+f._methodName}).filter(function(n,i,a){return 0===i||n!==a[i-1]}).slice(0,14).join(" < ")}\n'
)

TU = 'function tu(e){var t=bn;return Vt(Ft(e),e,t?eu(t):null)}'
TRIP = 'stepTrip(n,e,t,a,r){var i=n.stepLimit||2e7;'
BG0 = 'n._bgSteppingInSpin=!0;try{if(0===(l=n.stepBackgroundThreads(4))'
BG1 = 'finally{n._bgSteppingInSpin=!1}}s=kc.nowMs()-t'
ADV = 'n._bgVirtualNowMs=a+e,'
G = 'globalThis.__s15&&globalThis.__s15.T'

recipes = [
    {'id': 'S15-320-helpers', 'target': 'jvm:js_translator.js', 'anchor': TU, 'replacement': HELPERS + TU},
    {'id': 'S15-320-trip', 'target': 'jvm:js_translator.js', 'anchor': TRIP,
     'replacement': 'stepTrip(n,e,t,a,r){n._bgActiveFiber||(globalThis.__s15||__s15mk()).trip(a);var i=n.stepLimit||2e7;'},
    {'id': 'S15-320-bg-start', 'target': 'jvm:js_translator.js', 'anchor': BG0,
     'replacement': 'n._bgSteppingInSpin=!0;var __s15b=performance.now();try{if(0===(l=n.stepBackgroundThreads(4))'},
    {'id': 'S15-320-bg-end', 'target': 'jvm:js_translator.js', 'anchor': BG1,
     'replacement': 'finally{n._bgSteppingInSpin=!1;' + G + '&&(globalThis.__s15.T.bg+=performance.now()-__s15b)}}s=kc.nowMs()-t'},
    {'id': 'S15-320-clock', 'target': 'jvm:js_translator.js', 'anchor': ADV,
     'replacement': 'n._bgVirtualNowMs=a+e,' + G + '&&(globalThis.__s15.T.adv+=e),'},
]
OUT.parent.mkdir(parents=True, exist_ok=True)
OUT.write_text(json.dumps(recipes, indent=1), encoding='utf-8')
print('wrote', OUT, len(recipes), 'entries')
