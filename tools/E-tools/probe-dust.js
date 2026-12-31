()=>{const rt=__minecraftEngineSite.engine.runtime,q=rt,out={};
// E9 test probe (read-only): how DustParticleOptions is held, and whether its REDSTONE answers Polytone's accessor.
const t='net/minecraft/core/particles/DustParticleOptions',A='net/mehvahdjukaar/polytone/mixins/accessor/DustParticleOptionAccessor';
const V=rt._modLoader&&rt._modLoader.mixins,E=rt._engine;
const st=(k,f)=>{try{out[k]=f()}catch(e){out[k]='ERR '+String(e&&(e.message||e)).slice(0,200)}};
st('isTable',()=>!!(E&&E.isTable&&E.isTable(t)));st('defined',()=>!!q.getDefinedClass(t));st('native',()=>!!(q.nativeClasses&&q.nativeClasses.has(t)));
st('targets',()=>V.targets&&V.targets.indexOf?V.targets.indexOf(t)>=0:typeof V.targets);st('mixinsTargeting',()=>V.mixinsTargeting(t));
st('dropped',()=>(V.dropped||[]).filter(d=>/Dust|polytone/i.test(JSON.stringify(d))).map(d=>JSON.stringify(d).slice(0,200)).slice(0,5));
st('def',()=>{const d=q._resolveClassNoInit(t);return d?{name:d.name,isNative:!!d.isNative,eng:d._eng,interfaces:d.interfaces,hasSet:!!(d.methods&&d.methods['setColor(I)V']),defSet:!!(d.methodDefs&&d.methodDefs['setColor(I)V']),fields:Object.keys(d.fields||{}).slice(0,10)}:null});
st('accDef',()=>{const d=q._resolveClassNoInit(A);return d?{iface:!!(d.accessFlags&512),defined:!!q.getDefinedClass(A)}:null});
let R=null;st('redstone',()=>{R=rt.getStatic(t,'REDSTONE','L'+t+';');return R?{cls:R.__cls,keys:Object.keys(R).slice(0,12),eng:R.__e!==undefined}:null});
st('instanceOf',()=>typeof rt.isInstanceOf==='function'?rt.isInstanceOf(R,A):typeof rt.instanceOf==='function'?rt.instanceOf(R,A):'no fn');
st('roundTrip',()=>{const c0=rt.invokeVirtual(R,'getColor','()Lorg/joml/Vector3f;',[]),x0=c0?[c0.x,c0.y,c0.z]:null;rt.invokeInterface(R,A,'setColor','(I)V',[0x00FF00]);const c1=rt.invokeVirtual(R,'getColor','()Lorg/joml/Vector3f;',[]);const x1=c1?[c1.x,c1.y,c1.z]:null;rt.invokeInterface(R,A,'setColor','(I)V',[rt.getStatic(t,'REDSTONE_PARTICLE_COLOR','I')]);return{before:x0,afterGreen:x1}});st('cast',()=>{rt.checkCast?rt.checkCast(R,A):0;return rt.isInstanceOf(R,A)});st('rtFns',()=>Object.keys(Object.getPrototypeOf(rt)).filter(k=>/instance|cast|addInterface|interface/i.test(k)).slice(0,30));
st('addIfaceSrc',()=>String(rt.addInterface).slice(0,600));
console.log('[E9-dust] '+JSON.stringify(out));return out}
