"""S23 diag 561 (measurement only, do NOT fold in): per-thread accounting of the background threads that main-thread
loop checks (stepTrip -> stepBackgroundThreads(4) -> __qp1Step, flag _bgSteppingInSpin) run inside each long browser task.
At the end of every [S15] long browser task (>= 5 s) it prints
  [S23] threads in task from X s: <name> | run class | ms | slices | ops | end states | top frames at slice end
Writes S23\\diag\\561-S23-diag.json (applied after 550)."""
import json, os, sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S23-b93-yacl-task'
t = open(os.path.join(S, 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8').read()
FN = r'''function __s23fr(f){try{return String(f.cls&&f.cls.name||"?").split("/").pop()+"."+(f.method&&f.method.name||"?")}catch(x){return"?"}}
function __s23acc(T,h,ms,ops){var M=T.th||(T.th=new Map),o=h&&h.threadObj,fr=h.frames||[],k=String(o&&o._name||"thread")+" | "+(fr.length?String(fr[0].cls&&fr[0].cls.name||"?"):"(no frames)");
var e=M.get(k);if(!e){e={ms:0,n:0,ops:0,st:new Map,top:new Map};M.set(k,e)}e.ms+=ms;e.n++;e.ops+=ops;var s=(h.done?"done":h.state);e.st.set(s,(e.st.get(s)||0)+1);
var p=[];for(var i=fr.length-1;i>=0&&p.length<3;i--)p.push(__s23fr(fr[i]));var q=p.join("<");e.top.set(q,(e.top.get(q)||0)+1)}
globalThis.__s23p=function(T,d){try{var M=T.th;if(!M)return;var L=Array.from(M.entries()).sort(function(a,b){return b[1].ms-a[1].ms}).slice(0,10);
for(var j=0;j<L.length;j++){var k=L[j][0],e=L[j][1],st=Array.from(e.st.entries()).map(function(x){return x[0]+":"+x[1]}).join(","),
tp=Array.from(e.top.entries()).sort(function(a,b){return b[1]-a[1]}).slice(0,4).map(function(x){return x[0]+" x"+x[1]}).join(" ; ");
console.info("[S23] task from "+(T.t0/1e3).toFixed(1)+" s ("+(d/1e3).toFixed(1)+" s, "+T.trips+" checks): thread "+k+" | "+e.ms.toFixed(0)+" ms | "+e.n+" slices | "+e.ops+" ops | end "+st+" | top "+tp)}}catch(x){console.info("[S23] print failed "+x)}};
'''
E = [
    ('S23-561a-fns', 'function __s15st(){', FN + 'function __s15st(){'),
    ('S23-561b-acc', 'f=Math.min(u,o-s),s+=Sa(this,h,f,l),d++,', 'f=Math.min(u,o-s);var __s23o=Sa(this,h,f,l);s+=__s23o,d++,this._bgSteppingInSpin&&globalThis.__s15&&globalThis.__s15.T&&__s23acc(globalThis.__s15.T,h,Sn()-g0,__s23o),'),
    ('S23-561c-print', 'S.n++;console.info("[S15]"+W+" long browser task: at least "', 'globalThis.__s23p&&globalThis.__s23p(T,d);S.n++;console.info("[S15]"+W+" long browser task: at least "'),
]
R = []
for nm, a, r in E:
    assert t.count(a) == 1, (nm, t.count(a))
    t = t.replace(a, r, 1)
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
os.makedirs(os.path.join(S, 'diag'), exist_ok=True)
json.dump(R, open(os.path.join(S, 'diag', '561-S23-diag.json'), 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', 'translator-561.js'), 'w', encoding='utf-8').write(t)
print('ok x1', [x['id'] for x in R])
