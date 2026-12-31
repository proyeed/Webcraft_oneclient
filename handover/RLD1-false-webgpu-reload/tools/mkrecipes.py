r"""RLD1: write recipes 395 (fiber monitor atomicity, translator) and 396 (WebGPU fallback needs GPU evidence).
usage: python mkrecipes.py   -> RLD1-false-webgpu-reload\recipes\395-RLD1-fiber-monitor-slices.json, 396-RLD1-gpu-evidence-fallback.json"""
import json, os
R = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\recipes'
os.makedirs(R, exist_ok=True)

# ---------------------------------------------------------------- 395
# Background Java threads are interpreted fibers (Sa). A fiber is preempted after F steps or at the wall-clock deadline V,
# at ANY instruction. Java monitors (_monEnter/_monExit) are only counters, so a fiber preempted inside synchronized(x)
# lets the main thread (or another fiber) enter the same synchronized(x): no mutual exclusion. kotlinx's
# CoroutineScheduler.createNewWorker (main thread, from dispatch) and Worker.tryTerminateWorker (a fiber) both rely on
# synchronized(workers); interleaved, they leave the parked-workers stack top pointing at a worker that is not parked
# (nextParkedWorker == NOT_IN_STACK), and parkedWorkersStackPop retries forever.
# Fix: a fiber that holds a monitor it took in interpreted code is not preempted until it releases it (bounded: at most
# 4M extra steps or 200 ms past the deadline, then it is preempted as before and counted). Blocking (wait/park/sleep)
# still yields at once through the existing 'oh' path, so wait() inside synchronized works as before.
MON = 'case 194:var en=c.pop();l._monEnter(en),s.idx++;break;case 195:var tn=c.pop();l._monExit(tn),s.idx++;break;'
MON_NEW = ('case 194:var en=c.pop();l._monEnter(en),t._monHeld=(t._monHeld|0)+1,s.idx++;break;'
           'case 195:var tn=c.pop();l._monExit(tn),0<t._monHeld&&t._monHeld--,s.idx++;break;')
LOOP = 'for(;0<t.frames.length&&a<F;){if(0==(1023&a)&&0<a&&Sn()>=V)return a;'
LOOP_NEW = ('for(;0<t.frames.length&&(a<F||0<t._monHeld&&a<F+4e6);){if(0==(1023&a)&&0<a&&Sn()>=V){var __rm=globalThis.__rld1m||(globalThis.__rld1m={held:0,forced:0});'
            'if(!(0<t._monHeld))return a;if(Sn()>=V+200)return __rm.forced++,a;__rm.held++}')
r395 = [
    {"id": "RLD1-395-fiber-monitor-count", "target": "jvm:js_translator.js", "anchor": MON, "replacement": MON_NEW, "count": 1},
    {"id": "RLD1-395-fiber-no-preempt-in-monitor", "target": "jvm:js_translator.js", "anchor": LOOP, "replacement": LOOP_NEW, "count": 1},
]

# ---------------------------------------------------------------- 396
# (a) WebMain's frame catch (compiled into the engine wasm) reloads with WebGL2 when
#     live() && (deviceLost() || (frames < STARTUP_FRAMES && consecutiveFrameFailures >= 2)).
#     The second half fires on ANY exception (a mod's loop budget inside Render Frame here). In the beta.93 engine wasm the
#     check is the 19 bytes below:  global.get frames; i32.const 300; i32.ge_s; br_if 1; global.get failures; i32.const 2;
#     i32.lt_s; br_if 1   (taken branches skip the reload).  The patch rewrites i32.const 300 as i32.const 0 (LEB 80 00,
#     same length, valid padded LEB), so frames >= 0 always skips: a failing frame reloads only when deviceLost() says so.
# (b) deviceLost() is WebGpuNatives.healthFlags() < 0, a JSBody. Its body is rewritten (repairOfflineAssetBody0, the hook
#     every JSBody passes through) so that, during start-up (GPU frames < 300), it also returns -1 when NEW WebGPU errors
#     (uncapturederror, shader/pipeline compile, readback, swapchain, device lost) arrived since the last presented frame.
#     So a start-up frame that fails with the GPU at fault still falls back to WebGL2; one that fails from a JVM-side
#     exception with no GPU error does not, and the frame loop goes on (recordFailure / recoverAfterFrameFailure).
SIG = [0x23, 0xed, 0x94, 0x0a, 0x41, 0xac, 0x02, 0x4e, 0x0d, 0x01, 0x23, 0x86, 0x93, 0x05, 0x41, 0x02, 0x48, 0x0d, 0x01]
WRAP = r'''(function(){if(window.__rld1Wasm)return;var W=window.__rld1Wasm={patched:0,already:0,seen:0,at:-1};
var S=[%s];
function find(u,v){var n=S.length,c=0,p=-1;for(var i=u.indexOf(S[0]);i>=0&&i<=u.length-n;i=u.indexOf(S[0],i+1)){var k=1;while(k<n&&u[i+k]===(k===5?v[0]:k===6?v[1]:S[k]))k++;if(k===n){c++;p=i;if(c>1)return -2}}return c===1?p:-1}
function fix(s){try{var u=s instanceof Uint8Array?s:s instanceof ArrayBuffer?new Uint8Array(s):ArrayBuffer.isView(s)?new Uint8Array(s.buffer,s.byteOffset,s.byteLength):null;
if(!u||u.length<4e7||u[0]!==0||u[1]!==97||u[2]!==115||u[3]!==109)return s;W.seen++;
var at=find(u,[0xac,0x02]);if(at>=0){u[at+5]=0x80;u[at+6]=0;W.patched++;W.at=at;console.info("[RLD1] engine wasm: a failing frame now reloads with WebGL2 only on GPU evidence (device lost, or new WebGPU errors during start-up), not on any exception; patched at byte "+at);return s}
at=find(u,[0x80,0]);if(at>=0){W.already++;W.at=at;console.info("[RLD1] engine wasm: frame-failure check already patched at byte "+at);return s}
console.warn("[RLD1] engine wasm: frame-failure check not found exactly once; left as is (other engine build?)")}catch(e){console.warn("[RLD1] engine wasm patch skipped: "+e)}return s}
var A=WebAssembly,oc=A.compile,oi=A.instantiate,os=A.compileStreaming,ois=A.instantiateStreaming;
A.compile=function(s){var a=Array.prototype.slice.call(arguments);a[0]=fix(s);return oc.apply(this,a)};
A.instantiate=function(s){var a=Array.prototype.slice.call(arguments);if(!(s instanceof A.Module))a[0]=fix(s);return oi.apply(this,a)};
function big(r){var n=0;try{n=+r.headers.get("content-length")||0}catch(e){}return n}
if(os)A.compileStreaming=function(r,o){var a=arguments,t=this;return Promise.resolve(r).then(function(x){if(!x||typeof x.arrayBuffer!=="function"||(big(x)&&big(x)<4e7))return os.apply(t,a);
return x.arrayBuffer().then(function(b){var u=fix(new Uint8Array(b));return a.length>1?oc.call(A,u,o):oc.call(A,u)})})};
if(ois)A.instantiateStreaming=function(r,i,o){var a=arguments,t=this;return Promise.resolve(r).then(function(x){if(!x||typeof x.arrayBuffer!=="function"||(big(x)&&big(x)<4e7))return ois.apply(t,a);
return x.arrayBuffer().then(function(b){var u=fix(new Uint8Array(b));return a.length>2?oi.call(A,u,i,o):oi.call(A,u,i)})})};
window.__rld1FixWasm=fix})();''' % ','.join(str(b) for b in SIG)
BOOT6 = '"use strict";(()=>{window.__minecraftProbeGlRenderer=function(){'
HF_OLD = "return window.__mcgpu?window.__mcgpu.errors:0;"
HF_NEW = ("var __g=window.__mcgpu;if(__g&&__g.frames<300){if(__g.__rld1F!==__g.frames){__g.__rld1F=__g.frames;__g.__rld1E=__g.errors;}"
          "else if(__g.errors>__g.__rld1E){if(!__g.__rld1Said){__g.__rld1Said=1;console.warn('[RLD1] start-up frame failing with '+(__g.errors-__g.__rld1E)+' new WebGPU error(s) (last: '+__g.lastError+'): counted as a GPU failure');}return -1;}}"
          "return __g?__g.errors:0;")
RT = 'function repairOfflineAssetBody0(body){\nif(typeof body!=="string")return body;\n'
RT_NEW = (RT + 'if(body.indexOf("__minecraftWebGpuState")>=0&&body.indexOf("window.__mcgpu.lost){return  -1;}' + HF_OLD + '")>=0)'
          'return body.replace(' + json.dumps(HF_OLD) + ',' + json.dumps(HF_NEW) + ');\n')
r396 = [
    {"id": "RLD1-396-engine-wasm-frame-check", "target": "boot:6", "anchor": BOOT6, "replacement": '"use strict";' + WRAP + '(()=>{window.__minecraftProbeGlRenderer=function(){', "count": 1},
    {"id": "RLD1-396-healthflags-gpu-evidence", "target": "js_all:runtime.js", "anchor": RT, "replacement": RT_NEW, "count": 1},
]
json.dump(r395, open(os.path.join(R, '395-RLD1-fiber-monitor-slices.json'), 'w', encoding='utf-8'), indent=1)
json.dump(r396, open(os.path.join(R, '396-RLD1-gpu-evidence-fallback.json'), 'w', encoding='utf-8'), indent=1)
open(os.path.join(R, '..', 'tools', 'wrap396.js'), 'w', encoding='utf-8').write(WRAP)
print('wrote 395 (%d) 396 (%d)' % (len(r395), len(r396)))
