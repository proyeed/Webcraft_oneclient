"""NET4: build recipes\\740-NET4-gate-async-futures.json (REPLACES NET3's 730: it carries 730's entries with the
fixed gate, plus the CompletableFuture entries) from src\\740-net4-gate-async.js. Checks every anchor matches exactly
once on the B33S b93-33s translators (lithium, plain; they already carry NET2's 700 and no 730), applies the recipe
to copies and writes work\\translator-<tag>-740.js for node --check and the offline harness. usage: python mk740.py"""
import json, hashlib, sys
from pathlib import Path
N = Path(__file__).resolve().parent.parent
B33 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\src')
SRC = (N / 'src' / '740-net4-gate-async.js').read_text(encoding='utf-8')
T = 'jvm:js_translator.js'
E = []
def add(i, why, a, r): E.append({'id': 'NET4-740-' + i, 'why': why, 'target': T, 'anchor': a, 'replacement': r})

# ---- 730's entries (a-i), with the fixed gate in the helper -------------------------------------------------------
JA = 'function ja(a,n,r,i,e,l){if(l&&"object"==typeof l&&(l._shutdown||l._shut))throw a.makeException(uc+"RejectedExecutionException","Executor has been shut down");'
add('a-helper', 'NET4 (replaces 730-a): net3/net4 helpers (URLConnection reachability, gate that admits Webcraft lambda proxies, fiber submit, future settle, CompletableFuture async gate) before ja().', JA, SRC + JA)
JI = 'return ha(a,l,s),t}let t=r||void 0===i?null:i,o=null,u=0|a._execDepth;'
add('b-submit-fiber', 'NET4 (=730-b): ExecutorService.submit of a task that reaches URL/URLConnection network calls runs on a background fiber (PC: pool thread); other tasks unchanged.',
    JI, 'return ha(a,l,s),t}var net3J=net3Submit(a,n,r,i,e,l);if(net3J)return net3J;let t=r||void 0===i?null:i,o=null,u=0|a._execDepth;')
RB = '_isPoolWorker:!0,_interruptibleWait:!1,_pendingInterrupt:!1,frames:[t],state:"RUNNABLE",wakeAtMs:0,waitObj:null,waitQueue:null,unparkPermit:!1,_retryInvoke:!1,done:!1}'
add('c-fiber-future', 'NET4 (=730-c): the pool-worker fiber made for a gated task carries its Future (taken once).', RB, RB[:-1] + ',_net3Fut:this._net3Next?[this._net3Next,this._net3Next=null][0]:null}')
AN = 'i._pendingQueue&&0<i._pendingQueue.length&&fa(e,i,4,Sn()+2)}function Mn('
add('d-settle-on-end', 'NET4 (=730-d): when the fiber ends, its Future settles (value or exception).', AN, 'i._pendingQueue&&0<i._pendingQueue.length&&fa(e,i,4,Sn()+2);t&&t._net3Fut&&net3Settle(e,t)}function Mn(')
RET = 'if(t.frames.pop(),!(0<t.frames.length))return An(l,t),a;On(t.frames[t.frames.length-1].stack,Ea,Ma)'
add('e-callable-result', 'NET4 (=730-e): a gated Callable/Supplier fiber keeps its entry frame\'s return value for the Future.', RET, 'if(t.frames.pop(),!(0<t.frames.length))return t._net3Fut&&(t._net3Ret=Ma),An(l,t),a;On(t.frames[t.frames.length-1].stack,Ea,Ma)')
MN = 'ga(t,e.threadObj,e._execObj||null,n,e.entryClsName),An(t,e)}'
add('f-task-exception', 'NET4 (=730-f): an exception that ends a gated fiber goes into its Future (PC FutureTask/AsyncSupply), not to the uncaught handler.', MN, 'e._net3Fut?e._net3Err=n:ga(t,e.threadObj,e._execObj||null,n,e.entryClsName),An(t,e)}')
PL = 'limit:(0|conn._connectTimeout)+(0|conn._readTimeout)};'
add('g-timeout-plan', 'NET4 (=730-g): keep the mod\'s connect and read timeouts apart (Java semantics).', PL, 'limit:(0|conn._connectTimeout)+(0|conn._readTimeout),net3C:0|conn._connectTimeout,net3R:0|conn._readTimeout};')
DL = 'rec.abort=ctl;if(0<plan.limit)rec.deadline=Date.now()+plan.limit;'
add('h-header-deadline', 'NET4 (=730-h): until the response headers arrive the deadline is connect+read, and only when the mod set both (a 0 timeout is infinite on a PC).',
    DL, 'rec.abort=ctl;if(0<plan.net3C&&0<plan.net3R)rec.deadline=Date.now()+plan.net3C+plan.net3R;')
BODY = '.then(function(resp){return resp.arrayBuffer().then(function(buf){var pairs=[];resp.headers.forEach(function(value,name){pairs.push([name,value])});0===rec.state&&net2Done(rec,resp.status,resp.statusText,pairs,new Uint8Array(buf))})})'
BODY_NEW = ('.then(function(resp){rec.deadline=0<plan.net3R?Date.now()+plan.net3R:0;var pairs=[],parts=[],size=0;resp.headers.forEach(function(value,name){pairs.push([name,value])});'
            'function net3Fin(){var bytes=new Uint8Array(size),at=0;for(var k=0;k<parts.length;k++){bytes.set(parts[k],at);at+=parts[k].length}0===rec.state&&net2Done(rec,resp.status,resp.statusText,pairs,bytes)}'
            'if(!resp.body||"function"!=typeof resp.body.getReader)return resp.arrayBuffer().then(function(buf){parts.push(new Uint8Array(buf));size=buf.byteLength;net3Fin()});'
            'var rd=resp.body.getReader();function net3Pump(){return rd.read().then(function(x){if(0!==rec.state){try{rd.cancel()}catch(err){}return}if(x.done)return net3Fin();parts.push(x.value);size+=x.value.length;0<plan.net3R&&(rec.deadline=Date.now()+plan.net3R);return net3Pump()})}return net3Pump()})')
add('i-read-timeout-per-read', 'NET4 (=730-i): the read timeout restarts at every body chunk, as SO_TIMEOUT does per read on a PC.', BODY, BODY_NEW)

# ---- new in 740 -----------------------------------------------------------------------------------------------------
SA = 'Sa(this,t,n?12e3:25e3,Sn()+(n?1.5:2.5)),t.done&&'
add('j-defer-async-fiber', 'NET4: a CompletableFuture async fiber is queued for the background scheduler instead of being stepped inside supplyAsync, so a render-thread join() right after it steps the task inside its own wait.',
    SA, 't._net3Fut&&t._net3Fut.net4Defer||' + SA)
LT = '(T.samIface==="java/util/function/Supplier"||T.samIface==="java/util/concurrent/Callable")&&'
MK = 'if(T.make)return r=T.make(...c),0===h&&(x.cachedTarget=r),r;'
add('k-record-make-target', 'NET4: a compiled-code Supplier/Callable lambda proxy (fast make path) records its impl method and captured values as __net4Lt (read only by the network-task gate; interpreter dispatch unchanged).',
    MK, 'if(T.make)return r=T.make(...c),' + LT + 'r&&"object"==typeof r&&void 0===r.__lambdaTarget&&(r.__net4Lt={mh:T.implMh,captured:c.slice(),direct:T.canFast}),0===h&&(x.cachedTarget=r),r;')
PX = 'return T.samIface===lc+"Runnable"&&(t.__lambdaTarget={mh:e,captured:u,direct:T.canFast,bgRunnable:T.canBg}),0===h&&(x.cachedTarget=t),t}'
add('l-record-proxy-target', 'NET4: the same record for Supplier/Callable proxies made by makeProxy (Runnable proxies already carry __lambdaTarget).',
    PX, 'return T.samIface===lc+"Runnable"&&(t.__lambdaTarget={mh:e,captured:u,direct:T.canFast,bgRunnable:T.canBg}),' + LT + '(t.__net4Lt={mh:e,captured:u,direct:T.canFast}),0===h&&(x.cachedTarget=t),t}')
WX = 'function w(e){return g(e),function(){return _(e,v,"get",wc,xc)}}function X(e){return g(e),function(){return _(e,m,"run","()V",xc),null}}'
add('m-task-object', 'NET4: the supplyAsync/runAsync task closures keep the Java Supplier/Runnable, so the gate can look at its code.',
    WX, 'function w(e){g(e);var f=function(){return _(e,v,"get",wc,xc)};return f.net4Obj=e,f.net4Sup=!0,f}function X(e){g(e);var f=function(){return _(e,m,"run","()V",xc),null};return f.net4Obj=e,f}')
CC = 'function C(t,e,a){function n(){if(!L(t))try{S(t,e(),null)}catch(e){S(t,null,b(p(e)))}I(t)}return null===a?Q(n)'
add('n-async-gate', 'NET4: supplyAsync/runAsync/completeAsync of a task that reaches URL/URLConnection network calls runs on a background fiber (PC: common pool or the given Webcraft pool); the fiber end completes the future as AsyncSupply/AsyncRun do (CompletionException-wrapped error, dependents fired). Other tasks and other executors unchanged.',
    CC, 'function C(t,e,a){function n(){if(!L(t))try{S(t,e(),null)}catch(e){S(t,null,b(p(e)))}I(t)}if(net4Async(l,t,e,a,function(v,x){x?S(t,null,b(p(x))):S(t,v,null),I(t)}))return t;return null===a?Q(n)')
WW = 'if(null!==l._engine&&l._engine.drain(e))return 1;if(t<0)return z(function(){return L(e)},2e4);let n=E()+t;return z(function(){return L(e)||E()>=n},Math.min(t,2e4)),L(e)}'
add('o-main-wait-flag', 'NET4: while a thread that is not a yielding fiber waits in get/join, net4MainWait > 0 (that thread is blocked, as on a PC).',
    WW, 'net4MainWait++;try{if(null!==l._engine&&l._engine.drain(e))return 1;if(t<0)return z(function(){return L(e)},2e4);let n=E()+t;return z(function(){return L(e)||E()>=n},Math.min(t,2e4)),L(e)}finally{net4MainWait--}}')
NS = 'if(net2CanWait()&&"function"==typeof globalThis.fetch){'
add('p-blocked-waiter-request', 'NET4: a request that starts while a get/join waiter blocks the page uses 700\'s blocking request (the PC waiter is blocked too); a fetch would never settle inside that synchronous wait.',
    NS, 'if(net2CanWait()&&!(0<net4MainWait)&&"function"==typeof globalThis.fetch){')

out = N / 'recipes' / '740-NET4-gate-async-futures.json'
out.write_text(json.dumps(E, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes sha256', hashlib.sha256(out.read_bytes()).hexdigest().upper())
ok = True
for tag in ('b33L', 'b33P'):
    s = (B33 / tag / 'jvm_js_translator.js').read_text(encoding='utf-8')
    for e in E:
        c = s.count(e['anchor']); print(tag, e['id'], 'anchor count', c)
        if c != 1: ok = False; continue
        s = s.replace(e['anchor'], e['replacement'])
    (N / 'work' / f'translator-{tag}-740.js').write_text(s, encoding='utf-8')
print('ALL ANCHORS x1' if ok else 'ANCHOR PROBLEM'); sys.exit(0 if ok else 1)
