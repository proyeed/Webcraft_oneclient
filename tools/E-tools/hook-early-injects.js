,((V,q)=>{try{
// E6 034: @Inject handlers at HEAD and TAIL/RETURN (not cancellable) for engine-run methods that have no engine hook slot.
// When Mixin transforms an engine class, the engine installs each changed method through its hook slot; a changed method without
// a slot is recorded in _engine.mixins.unhooked ("no hook for <class>.<method>") and its merged body never runs for the engine's
// own calls. For exactly those methods (and only those, so nothing runs twice), each simple @Inject that Mixin merged is attached
// with the engine's preWatch (HEAD) / postWatch (TAIL, RETURN) observers. The handler is Mixin's merged handler on the target
// class (handler$<id>$<mod>$<name>), compiled with the target class, so the mixin's static fields resolve on the target as Mixin
// merged them. It is called with the target object, the target's arguments and a CallbackInfo (CallbackInfoReturnable with the
// return value), as Mixin calls it. Cancellable injectors, @WrapMethod and the other injector kinds need an engine hook slot
// (the beta.84 hook list); they are logged as such.
if(!q||q.__e034)return;q.__e034=1;const E=q._engine;if(!E||"function"!=typeof E.preWatch||"function"!=typeof E.postWatch||!E.mixins||!Array.isArray(E.mixins.unhooked))return;
const CI="org/spongepowered/asm/mixin/injection/callback/CallbackInfo",CIR="org/spongepowered/asm/mixin/injection/callback/CallbackInfoReturnable";
const ty=a=>String(a&&(a.type||a.internalName)||""),val=(a,k)=>a&&a.values?a.values[k]:void 0;
const drop=new Set;for(const d of V.dropped||[])d&&d.mixin&&drop.add(String(d.mixin).replace(/\./g,"/"));
const isDropped=mx=>drop.has(mx)||[...drop].some(x=>mx.endsWith("/"+x)||x.endsWith("/"+mx));
let seen=0,att=0,needHook=0;const al=[],nl=[],done=new Set;
const plan=(cls,key)=>{const nm=key.slice(0,key.indexOf("(")),desc=key.slice(key.indexOf("(")),ret=desc.slice(desc.indexOf(")")+1),st0=[];
for(const mx of V.mixinsTargeting(cls)){if(isDropped(mx))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0!=(512&c.accessFlags))continue;
for(const mm of c.methods||[])for(const a of mm.annotations||[]){const t=ty(a);if(!/mixin\/injection\/|mixinextras\/injector\//.test(t))continue;
const ms=[].concat(val(a,"method")||[]).map(s=>{s=String(s||"");const p=s.indexOf("(");let n=p>=0?s.slice(0,p):s,d=p>=0?s.slice(p):null;if(n.indexOf(";")>=0)n=n.slice(n.lastIndexOf(";")+1);return[n,d]});
if(!ms.some(([n,d])=>n===nm&&(!d||d===desc)))continue;
const ats=[].concat(val(a,"at")||[]).map(x=>String(val(x,"value")||"")),canc=!!val(a,"cancellable");
const where=/mixin\/injection\/Inject;?$/.test(t)&&!canc&&1===ats.length?"HEAD"===ats[0]?"pre":"TAIL"===ats[0]||"RETURN"===ats[0]?"post":null:null;
st0.push({mx,mm,where,why:where?null:(t.replace(/^.*\//,"").replace(";","")+(canc?" cancellable":"")+" "+ats.join("|"))})}}return{nm,desc,ret,list:st0}};
const scan=()=>{const U=E.mixins.unhooked;for(;seen<U.length;seen++){const e=String(U[seen]),i=e.indexOf(".",e.lastIndexOf("/"));if(i<0)continue;const cls=e.slice(0,i),key=e.slice(i+1);if(done.has(e))continue;done.add(e);
try{const d=q._resolveClassNoInit(cls),pl=plan(cls,key);if(!d||!d.methodDefs)continue;const st=!!(d.methodDefs[key]&&0!=(8&d.methodDefs[key].accessFlags));
for(const it of pl.list){if(!it.where){needHook++,nl.length<120&&nl.push(cls.slice(cls.lastIndexOf("/")+1)+"."+pl.nm+"<-"+it.mx.slice(it.mx.lastIndexOf("/")+1)+"."+it.mm.name+" ("+it.why+")");continue}
const re=new RegExp("^handler\\$[A-Za-z0-9]+\\$[^$]+\\$"+it.mm.name.replace(/[$]/g,"\\$")+"$"),hs=Object.keys(d.methodDefs).filter(k=>{const m=d.methodDefs[k];return m&&re.test(m.name)&&m.descriptor===it.mm.descriptor});
if(1!==hs.length){nl.length<120&&nl.push(cls.slice(cls.lastIndexOf("/")+1)+"."+pl.nm+"<-"+it.mm.name+" (merged handler "+(hs.length?"ambiguous":"not found")+")");continue}
const hm=d.methodDefs[hs[0]],hst=0!=(8&hm.accessFlags),hk=cls+"."+key+"<-"+hm.name;let fn=null,bad=0;
const call=(rt,args,res)=>{if(bad>3)return;try{fn=fn||q.compileMethod(hm._source||d,hm);if(!fn){bad=9;return}
const self=st?null:args[0],ps=st?args:args.slice(1),ci="V"===pl.ret?rt.newInstance(CI,"(Ljava/lang/String;Z)V",[pl.nm,0]):rt.newInstance(CIR,"(Ljava/lang/String;ZLjava/lang/Object;)V",[pl.nm,0,void 0===res?null:res]);
fn(rt,hst?[...ps,ci]:[self,...ps,ci])}catch(x){bad++;console.warn("[E-034] handler "+hk+" failed: "+(x&&(x.detailMessage||x.message)||x))}};
("pre"===it.where?E.preWatch(cls,key,(rt,args)=>call(rt,args)):E.postWatch(cls,key,(rt,args,res)=>call(rt,args,res)))&&(att++,al.length<80&&al.push(cls.slice(cls.lastIndexOf("/")+1)+"."+pl.nm+"<-"+hm.name+"@"+it.where))}}catch(x){console.warn("[E-034] "+e+": "+x)}}};
let n=0,last=-1;const tick=()=>{try{scan();if(att!==last){last=att;console.info("[E-034] unhooked engine methods seen: "+seen+" ("+E.mixins.unhooked.slice(0,40).join(", ")+"); HEAD/TAIL handlers attached: "+att+" ("+al.join(", ")+"); injectors that need an engine hook slot: "+needHook+" ("+nl.slice(0,60).join(", ")+")")}}catch(x){console.warn("[E-034] scan failed: "+x)}if(++n<600)setTimeout(tick,500)};
tick();
}catch(__x){console.warn("[E-034] install failed: "+__x)}})(V,ee)
