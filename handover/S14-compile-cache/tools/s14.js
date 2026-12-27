/*S14-300{*/
// S14 recipe 300: measures the "Compiling mods" step and says why the Mixin cache did or did not cover it.
// Read-only: it counts and times; it changes no class, no cache entry, no order of anything.
// Comment lines starting with // are dropped by mk300.py.
globalThis.__S14||(globalThis.__S14=(function(){
var S={q:0,i0:0,i1:0,w:0,wn:0,c:0,f:Object.create(null),plug:Object.create(null),sides:Object.create(null),last:null,lines:[]};
var PER_CLASS_MS=14.4;
function now(){return("undefined"!=typeof performance?performance:Date).now()}
function h32(s){var h=2166136261;s=String(s||"");for(var i=0;i<s.length;i++){h^=s.charCodeAt(i);h=Math.imul(h,16777619)>>>0}return("0000000"+h.toString(16)).slice(-8)}
function store(){try{return"undefined"!=typeof localStorage&&localStorage?localStorage:null}catch(e){return null}}
function sec(ms){return Math.round(ms/100)/10}
function out(s){S.lines.push(s);try{"undefined"!=typeof console&&console.log&&console.log(s)}catch(e){}}
S.now=now;
// reason a target is re-woven on every start (called where the translator forces it)
S.r=function(t,why,cfg){(S.f[why]||(S.f[why]=new Set)).add(t);cfg&&(S.plug[cfg]=1)};
S.wt=function(ms){S.w+=ms;S.wn++};
S.reset=function(){S.q=0;S.i0=0;S.i1=0;S.w=0;S.wn=0;S.c=0;S.f=Object.create(null);S.plug=Object.create(null)};
function plugins(configs,Le){var n=0;try{for(var i=0;i<configs.length;i++){try{var j=Le(configs[i]);j&&"string"==typeof j.plugin&&j.plugin.trim()&&n++}catch(e){}}}catch(e){}return n}
function count(why){return S.f[why]?S.f[why].size:0}
// kind: "partial" (normal path), "full-v15" or "full-v16" (no Mixin weave at all)
S.done=function(side,te,reused,total,ae,kind,configs,Le){
try{
if(S.sides[side])return;S.sides[side]=1;
var setup=+te.setup||0,apply=+te.apply||0,ms=setup+apply,st=store(),k="webcraft.s14.cold."+side+"."+h32(ae&&(ae.incKey||ae.key)||""),base=null;
try{base=st&&JSON.parse(st.getItem(k)||"null")}catch(e){base=null}
var forced=new Set,w;for(w in S.f)S.f[w].forEach(function(t){forced.add(t)});
var full="partial"!==kind,status,reason,saved=0,est=!1;
if(full){status="hit";reason="full: all "+total+" classes from the cache ("+("full-v15"===kind?"whole result":"every class matched")+"), no Mixin weave"}
else if(!ae){status="miss";reason="cache off: no IndexedDB, ?nomixincache=1, or the engine digests failed"}
else if(0===reused){status="miss";reason=ae.incHit?"saved classes do not match: a mod jar, the mod list, a mod config file or the engine changed since they were saved":"first start of this build and mod set here: nothing saved yet"}
else{status="hit";var rew=Math.max(0,total-reused),other=Math.max(0,rew-forced.size);
reason=reused+"/"+total+" classes from the cache, "+rew+" re-woven live (plugin pre/postApply "+count("plugin")+", multi-target interface mixins "+count("iface")+", mixin bytes missing "+count("nobytes")+", dropped or unmatched configs "+(count("dropped")+count("parent")+count("noconfig"))+", not cacheable ($Args$/synthetic/$md$) or changed "+other+"); Mixin setup runs live because "+plugins(configs||[],Le)+" config(s) have a Mixin plugin"}
if("miss"===status&&ae&&0===reused&&st){try{st.setItem(k,JSON.stringify({s:Math.round(setup),a:Math.round(apply),t:Date.now()}))}catch(e){}}
if("hit"===status){if(base&&isFinite(base.s)&&isFinite(base.a))saved=base.s+base.a-ms;else{saved=(full?total:reused)*PER_CLASS_MS;est=!0}}
out("[S14] compile cache "+status+" ("+side+") "+reason+" saved "+sec(Math.max(0,saved))+"s"+(est?" (estimate at "+PER_CLASS_MS+" ms per class: no first-start time of this build is stored here)":base&&"hit"===status?" (vs this build's first start here: "+sec(base.s+base.a)+" s)":""));
var insp=S.i1>S.i0?S.i1-S.i0:0;
out("[S14] "+side+" compile split: setup "+Math.round(setup)+" ms (Mixin start and config registration "+Math.round(S.q)+" ms, cache check "+Math.round(insp)+" ms, config and mixin scan and the rest "+Math.max(0,Math.round(setup-S.q-insp))+" ms), apply "+Math.round(apply)+" ms (live Mixin transforms "+S.wn+" class(es) in "+Math.round(S.w)+" ms, "+S.c+" served from the cache, defining classes and the rest "+Math.max(0,Math.round(apply-S.w))+" ms)"+(Object.keys(S.plug).length?"; plugin configs with pre/postApply: "+Object.keys(S.plug).slice(0,16).join(", "):""));
S.last={status:status,reason:reason,saved:Math.max(0,saved),est:est,side:side,setup:setup,apply:apply,forced:forced.size};
}catch(e){}
};
return S})());
/*}S14-300*/
