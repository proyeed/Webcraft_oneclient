"""NET3: build recipes\\730-NET3-submit-fiber-timeouts.json from src\\730-net3-submit-fiber.js, check every anchor
matches exactly once on the b93-33s translators (lithium and plain, which already carry NET2's 700), apply to copies
and write work\\translator-<tag>-730.js for node --check and the offline harness. usage: python mk730.py"""
import json, hashlib, sys
from pathlib import Path
N = Path(__file__).resolve().parent.parent
B33 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B33S-b93-33-stage\src')
SRC = (N / 'src' / '730-net3-submit-fiber.js').read_text(encoding='utf-8')
T = 'jvm:js_translator.js'
E = []
def add(i, why, a, r): E.append({'id': 'NET3-730-' + i, 'why': why, 'target': T, 'anchor': a, 'replacement': r})

JA = 'function ja(a,n,r,i,e,l){if(l&&"object"==typeof l&&(l._shutdown||l._shut))throw a.makeException(uc+"RejectedExecutionException","Executor has been shut down");'
add('a-helper', 'NET3: net3 helpers (URLConnection reachability over the task bytecode, fiber submit, future settle) before ja().', JA, SRC + JA)
JI = 'return ha(a,l,s),t}let t=r||void 0===i?null:i,o=null,u=0|a._execDepth;'
add('b-submit-fiber', 'NET3: ExecutorService.submit of a task that reaches URL/URLConnection network calls runs on a background fiber (PC: pool thread) instead of inline on the caller; other tasks unchanged.',
    JI, 'return ha(a,l,s),t}var net3J=net3Submit(a,n,r,i,e,l);if(net3J)return net3J;let t=r||void 0===i?null:i,o=null,u=0|a._execDepth;')
RB = '_isPoolWorker:!0,_interruptibleWait:!1,_pendingInterrupt:!1,frames:[t],state:"RUNNABLE",wakeAtMs:0,waitObj:null,waitQueue:null,unparkPermit:!1,_retryInvoke:!1,done:!1}'
add('c-fiber-future', 'NET3: the pool-worker fiber made for a NET3 submit carries its Future (taken once).', RB, RB[:-1] + ',_net3Fut:this._net3Next?[this._net3Next,this._net3Next=null][0]:null}')
AN = 'i._pendingQueue&&0<i._pendingQueue.length&&fa(e,i,4,Sn()+2)}function Mn('
add('d-settle-on-end', 'NET3: when the fiber ends, its Future settles (value or exception).', AN, 'i._pendingQueue&&0<i._pendingQueue.length&&fa(e,i,4,Sn()+2);t&&t._net3Fut&&net3Settle(e,t)}function Mn(')
RET = 'if(t.frames.pop(),!(0<t.frames.length))return An(l,t),a;On(t.frames[t.frames.length-1].stack,Ea,Ma)'
add('e-callable-result', 'NET3: a NET3 Callable fiber keeps its entry frame\'s return value for the Future.', RET, 'if(t.frames.pop(),!(0<t.frames.length))return t._net3Fut&&(t._net3Ret=Ma),An(l,t),a;On(t.frames[t.frames.length-1].stack,Ea,Ma)')
MN = 'ga(t,e.threadObj,e._execObj||null,n,e.entryClsName),An(t,e)}'
add('f-task-exception', 'NET3: an exception that ends a NET3 fiber goes into its Future (PC FutureTask), not to the uncaught handler.', MN, 'e._net3Fut?e._net3Err=n:ga(t,e.threadObj,e._execObj||null,n,e.entryClsName),An(t,e)}')
PL = 'limit:(0|conn._connectTimeout)+(0|conn._readTimeout)};'
add('g-timeout-plan', 'NET3: keep the mod\'s connect and read timeouts apart (Java semantics).', PL, 'limit:(0|conn._connectTimeout)+(0|conn._readTimeout),net3C:0|conn._connectTimeout,net3R:0|conn._readTimeout};')
DL = 'rec.abort=ctl;if(0<plan.limit)rec.deadline=Date.now()+plan.limit;'
add('h-header-deadline', 'NET3: until the response headers arrive the deadline is connect+read, and only when the mod set both (a 0 timeout is infinite on a PC, so no timeout is added).',
    DL, 'rec.abort=ctl;if(0<plan.net3C&&0<plan.net3R)rec.deadline=Date.now()+plan.net3C+plan.net3R;')
BODY = '.then(function(resp){return resp.arrayBuffer().then(function(buf){var pairs=[];resp.headers.forEach(function(value,name){pairs.push([name,value])});0===rec.state&&net2Done(rec,resp.status,resp.statusText,pairs,new Uint8Array(buf))})})'
BODY_NEW = ('.then(function(resp){rec.deadline=0<plan.net3R?Date.now()+plan.net3R:0;var pairs=[],parts=[],size=0;resp.headers.forEach(function(value,name){pairs.push([name,value])});'
            'function net3Fin(){var bytes=new Uint8Array(size),at=0;for(var k=0;k<parts.length;k++){bytes.set(parts[k],at);at+=parts[k].length}0===rec.state&&net2Done(rec,resp.status,resp.statusText,pairs,bytes)}'
            'if(!resp.body||"function"!=typeof resp.body.getReader)return resp.arrayBuffer().then(function(buf){parts.push(new Uint8Array(buf));size=buf.byteLength;net3Fin()});'
            'var rd=resp.body.getReader();function net3Pump(){return rd.read().then(function(x){if(0!==rec.state){try{rd.cancel()}catch(err){}return}if(x.done)return net3Fin();parts.push(x.value);size+=x.value.length;0<plan.net3R&&(rec.deadline=Date.now()+plan.net3R);return net3Pump()})}return net3Pump()})')
add('i-read-timeout-per-read', 'NET3: the read timeout restarts at every body chunk, as SO_TIMEOUT does per read on a PC; a slow but moving download no longer fails at connect+read.', BODY, BODY_NEW)

out = N / 'recipes' / '730-NET3-submit-fiber-timeouts.json'
out.write_text(json.dumps(E, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes sha256', hashlib.sha256(out.read_bytes()).hexdigest().upper())
ok = True
for tag in ('b33L', 'b33P'):
    s = (B33 / tag / 'jvm_js_translator.js').read_text(encoding='utf-8')
    for e in E:
        c = s.count(e['anchor']); print(tag, e['id'], 'anchor count', c)
        if c != 1: ok = False; continue
        s = s.replace(e['anchor'], e['replacement'])
    (N / 'work' / f'translator-{tag}-730.js').write_text(s, encoding='utf-8')
print('ALL ANCHORS x1' if ok else 'ANCHOR PROBLEM'); sys.exit(0 if ok else 1)
