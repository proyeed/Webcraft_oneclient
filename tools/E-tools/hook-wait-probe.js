,((V,q)=>{try{
// TEST-ONLY diagnostic (never in a build list). Registers globalThis.__eWaitDump[side](); the harness calls it from a native
// setInterval captured before Webcraft loads (E_GLSL/E_PROBE init script), because Webcraft's own timers stop while the game is
// stopped. Each dump lists every background fiber that is not done: state, thread name, wait target and its saved frames.
const side=(()=>{try{return typeof document==="undefined"?"worker":"page"}catch(x){return"?"}})();
const C=console,ol=(...a)=>C.log(...a);let dumps=0,prev="";
const nm=o=>{try{return o==null?"null":String(o.__cls||o.name||o.className||o.constructor&&o.constructor.name||typeof o)}catch(x){return"?"}};
const pv=v=>{try{if(v==null)return"null";if(typeof v!=="object")return String(v).slice(0,140);return String(v.name||v.className||v.__cls||v.n||"")+(v.desc||v.descriptor||v.d?" "+String(v.desc||v.descriptor||v.d).slice(0,140):"")}catch(x){return"?"}};
const fr=f=>{try{if(f==null)return"null";if(typeof f!=="object")return String(f).slice(0,160);
return "cls="+pv(f.cls)+" method="+pv(f.method)+" idx="+f.idx+(f.insns&&f.insns[f.idx]?" insn="+pv(f.insns[f.idx].op||f.insns[f.idx].opcode||f.insns[f.idx]):"")}catch(x){return"?"}};
const dump=()=>{try{if(dumps>=40)return;const T=q._bgThreads||[],out=[];let n=0;
for(const t of T){if(!t||t.done)continue;n++;const th=t.threadObj;let tn="";try{tn=th&&(th._name||th.name||th.__name)||""}catch(x){}
if(typeof tn==="object")tn=pv(tn);const wq=t.waitQueue||t.waitObj;let wd="-";try{wd=wq?nm(wq)+(wq._done!==void 0?" done="+wq._done:""):"-"}catch(x){}
out.push("[E-wait]  fiber "+String(tn).slice(0,60)+" state="+t.state+" waits="+wd+" wakeAt="+t.wakeAtMs+" frames="+(t.frames?t.frames.length:"-"));
if(t.frames)for(let i=t.frames.length-1,k=0;i>=0&&k<12;i--,k++)out.push("[E-wait]    at "+fr(t.frames[i]))}
const head="[E-wait] "+side+" fibers="+T.length+" live="+n+" active="+nm(q._bgActiveFiber)+" nativeDepth="+q._bgNativeDepth+" vnow="+q._bgVirtualNowMs+" currentModId="+q.currentModId+" timers="+(q._timers?q._timers.length:"-")+" mainFiber="+!!(q._mainThreadObj&&q._mainThreadObj._bgFiber);
if(dumps===0)try{const E=q._engine,ks=new Set();for(let o=E;o&&o!==Object.prototype;o=Object.getPrototypeOf(o))for(const k of Object.getOwnPropertyNames(o))ks.add(k);
out.unshift("[E-wait] engine members: "+[...ks].slice(0,300).join(","));const M=q._mainThreadObj;M&&out.unshift("[E-wait] main thread obj keys: "+Object.keys(M).slice(0,40).join(","))}catch(x){out.unshift("[E-wait] engine keys failed "+x)}
const body=out.join("\n");dumps++;if(body===prev){ol(head+" (fibers unchanged)");return}prev=body;ol(head+"\n"+body)}catch(x){ol("[E-wait] probe failed: "+x)}};
(globalThis.__eWaitDump||(globalThis.__eWaitDump={}))[side+"_"+Object.keys(globalThis.__eWaitDump||{}).length]=dump;
if(side==="worker"&&!globalThis.__eWaitWorkerTimer){globalThis.__eWaitWorkerTimer=1;try{setInterval(dump,20000)}catch(x){}}
ol("[E-wait] probe armed (test only), "+side)
}catch(__x){console.warn("[E-wait] probe install failed: "+__x)}})(V,ee)
