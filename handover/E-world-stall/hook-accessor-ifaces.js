,((V,q)=>{try{
// E-world-stall: mixin accessor/invoker interfaces on game classes that were defined before the mixin transformer was armed.
// Such classes never pass through the transformer, so Mixin's own output (the added interface and the generated
// accessor/invoker bodies) is missing and casts such as (BiomeAccessor) biome throw ClassCastException.
// Here the same result Mixin would give is applied to the already-defined class: the interface is added and every
// @Accessor/@Invoker method the class lacks is implemented on the target's real field or method.
let __n=0,__m=0,__ls=[],__dr=[],__ow=Object.prototype.hasOwnProperty;
for(const d of V.dropped||[])d&&d.mixin&&__dr.push(String(d.mixin).replace(/\./g,"/"));
const __mk=a=>{function e(e,t){return a(e,...t)}return e.__isCompiled=!0,e.__direct=a,e},
__an=(md,re)=>{for(const a of md.annotations||[]){const ty=String(a&&(a.type||a.internalName)||"");if(re.test(ty))return a}return null},
__val=a=>{let v=a&&a.values&&a.values.value;return Array.isArray(v)?v[0]:v},
__low=s=>s?s.charAt(0).toLowerCase()+s.slice(1):s;
// JS-bridge (native) game classes are never Mixin targets, so they are checked by name as well
const __ts=new Set(V.targets);if(q.nativeClasses)for(const k of q.nativeClasses.keys())__ts.add(k);
const __one=t=>{if(q.isAuthProtectedClass(t))return;
let d=q.getDefinedClass(t)||(q.nativeClasses&&q.nativeClasses.has(t)||q._engine&&q._engine.isTable&&q._engine.isTable(t)?q._resolveClassNoInit(t):null);if(!d)return;
for(const mx of V.mixinsTargeting(t)){
if(d.interfaces&&d.interfaces.indexOf(mx)>=0)continue;
if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;
const b=V.classBytes(mx);if(!b)continue;const c=Qa(b);if(!c||0==(512&c.accessFlags))continue;
const gen=[];for(const md of c.methods||[]){const aa=__an(md,/mixin\/gen\/Accessor;?$/),ii=aa?null:__an(md,/mixin\/gen\/Invoker;?$/);(aa||ii)&&gen.push([md,aa,ii])}
if(!gen.length)continue;
q.addInterface(t,mx,void 0)||(d.interfaces||(d.interfaces=[]),d.interfaces.indexOf(mx)<0&&d.interfaces.push(mx));__n++,__ls.length<40&&__ls.push(t.slice(t.lastIndexOf("/")+1)+"<-"+mx.slice(mx.lastIndexOf("/")+1));
for(const[md,aa,ii]of gen){const key=md.name+md.descriptor;if(d.methods&&__ow.call(d.methods,key)||d.methodDefs&&d.methodDefs[key])continue;
const st=0!=(8&md.accessFlags),ds=md.descriptor,ret=ds.slice(ds.indexOf(")")+1),par=ds.slice(1,ds.indexOf(")"));let fn=null;
if(aa){let nm=__val(aa),mm=/^(?:[\w]+\$)?(get|is|set)([A-Z].*)$/.exec(md.name);nm=nm||(mm?__low(mm[2]):null);if(!nm)continue;
// JS-bridge (native) classes keep a Java field x as this._x unless they declare it in fields
const nf=d.isNative&&!(d.fields&&__ow.call(d.fields,nm)),slot="_"+nm;
if("V"===ret){const fd=par;fn=st?__mk((rt,v)=>{rt.putStatic(t,nm,fd,v)}):__mk((rt,self,v)=>{nf&&self&&slot in self?self[slot]=v:rt.putField(self,t,nm,fd,v)})}
else fn=st?__mk(rt=>rt.getStatic(t,nm,ret)):__mk((rt,self)=>nf&&self&&slot in self?self[slot]:rt.getField(self,t,nm,ret))}
else{let nm=__val(ii),mm=/^(?:[\w]+\$)?(?:call|invoke|new|create)([A-Z].*)$/.exec(md.name);nm=nm||(mm?__low(mm[1]):null);if(!nm)continue;
if("<init>"===nm){const cd="("+par+")V";fn=__mk((rt,...a)=>rt.newInstance(t,cd,a))}
else fn=st?__mk((rt,...a)=>rt.invokeStatic(t,nm,ds,a)):__mk((rt,self,...a)=>rt.invokeVirtual(self,nm,ds,a,t))}
q.addMethod(t,md.name,ds,fn,void 0)||(d.methods&&(d.methods[key]=fn));__m++}}};
for(const t of __ts)__one(t);
// Class mixins that add interfaces (duck interfaces such as EntityCulling's EntityRendererInter) on the same early-defined
// classes: Mixin's own output for the class is produced once (V.transform on the class bytes) and the interfaces, fields and
// methods it added that the defined class lacks are installed from that output.
let __dk=0,__dm=0;const __du=[];
for(const t of __ts){try{if(q.isAuthProtectedClass(t))continue;const d=q.getDefinedClass(t)||(q.nativeClasses&&q.nativeClasses.has(t)||q._engine&&q._engine.isTable&&q._engine.isTable(t)?q._resolveClassNoInit(t):null);if(!d||d.isNative)continue;
let want=!1;for(const mx of V.mixinsTargeting(t)){const b=V.classBytes(mx),c=b?Qa(b):null;if(c&&0==(512&c.accessFlags)&&c.interfaces&&c.interfaces.some(i=>!(d.interfaces||[]).includes(i))){want=!0;break}}if(!want)continue;
const E=q._engine,raw=E&&(E.classBytes(t)||E.officialBytes(t));if(!raw)continue;const out=V.transform(t,raw);if(!out||out===raw)continue;const P=Qa(out);if(!P)continue;
for(const i of P.interfaces||[])(d.interfaces||[]).includes(i)||(q.addInterface(t,i,void 0)||(d.interfaces||(d.interfaces=[])).push(i),__dk++);
for(const f of P.fields||[])0==(8&f.accessFlags)&&q.addField(t,f,void 0);
const src=Object.assign(Object.create(d),{parsed:P,cp:P.cp,bootstrapMethods:P.bootstrapMethods});
for(const m of P.methods||[]){const key=m.name+m.descriptor;if(!m.code||"<init>"===m.name||"<clinit>"===m.name||d.methods&&__ow.call(d.methods,key)||d.methodDefs&&d.methodDefs[key])continue;const md=Object.assign({},m,{_source:src}),fn=q.compileMethod(src,md);fn&&q.addMethod(t,m.name,m.descriptor,fn,void 0)&&(__dm++,__du.length<30&&__du.push(t.slice(t.lastIndexOf("/")+1)+"."+m.name))}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] duck-interface pass for "+t+" failed: "+x)}}
"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin duck interfaces on early-defined classes: "+__dk+" interface(s), "+__dm+" method(s): "+__du.join(", "));
// a JS-bridge class registered after this pass gets the same treatment when it is registered
if("function"==typeof q.registerNativeClass&&!q.__kiroAccessorWrap){const __rn=q.registerNativeClass;q.__kiroAccessorWrap=!0;q.registerNativeClass=function(nm){const r=__rn.apply(this,arguments);try{const k=String(nm||"").replace(/\./g,"/");V.mixinsTargeting(k).length&&(__one(k),q._invalidateCaches&&q._invalidateCaches())}catch(x){}return r}}
// 26.2 TextureTarget(String,int,int,boolean useDepth,GpuFormat) is 26.3 TextureTarget(String,int,int,GpuFormat color,GpuFormat depth),
// with depth D32_FLOAT when useDepth (26.2 RenderTarget.createBuffers used D32_FLOAT). Chatting, Gnetum, ImmediatelyFast, PolyBlur,
// PolyCompose and PolyPlus call the 26.2 constructor (directly or as super()).
try{const TT="com/mojang/blaze3d/pipeline/TextureTarget",GF="Lcom/mojang/renderpearl/api/GpuFormat;",OLD="(Ljava/lang/String;IIZ"+GF+")V",NEW="(Ljava/lang/String;II"+GF+GF+")V";
if(q._classExists(TT)){const td=q._resolveClassNoInit(TT);if(td&&!(td.methods&&__ow.call(td.methods,"<init>"+OLD))&&!(td.methodDefs&&td.methodDefs["<init>"+OLD])){
q.addMethod(TT,"<init>",OLD,__mk((rt,self,nm,w,h,dep,fmt)=>{rt.invokeSpecial(self,TT,"<init>",NEW,[nm,w,h,fmt,dep?rt.getStatic("com/mojang/renderpearl/api/GpuFormat","D32_FLOAT",GF):null])}),void 0)&&__m++}}}catch(__y){"undefined"!=typeof console&&console.warn&&console.warn("[mods] TextureTarget 26.2 constructor port failed: "+__y)}
// More 26.2 members that 26.3 removed, rebuilt on the 26.3 code that replaced them:
// Window.getRefreshRate()I: 26.2 GLX._getRefreshRate = refresh rate of the window's monitor (0 when there is no video mode);
//   26.3 Window.findBestMonitor().currentMode().getRefreshRate(). Called by CWB, PolyCompose, PolyPlus, UniLib, WalksyLib.
// CommandSourceStack(CommandSource,Vec3,Vec2,ServerLevel,PermissionSet,String,Component,MinecraftServer,Entity): 26.3 keeps the names
//   in a NamesProvider; NamesProvider.constant(displayName) (26.3's own factory). Called by Collective, NBTac, Placeholder API.
//   shortcut: the 26.2 textName argument becomes displayName.getString(); upgrade to a two-name provider if a mod passes different names.
try{const __leg=[["com/mojang/blaze3d/platform/Window","getRefreshRate","()I",(rt,self)=>{const m=rt.invokeVirtual(self,"findBestMonitor","()Lcom/mojang/blaze3d/platform/Monitor;",[]),vm=m?rt.invokeVirtual(m,"currentMode","()Lcom/mojang/blaze3d/platform/VideoMode;",[]):null;return vm?0|Math.trunc(rt.invokeVirtual(vm,"getRefreshRate","()F",[])):0}],
["net/minecraft/commands/CommandSourceStack","<init>","(Lnet/minecraft/commands/CommandSource;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/Vec2;Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/server/permissions/PermissionSet;Ljava/lang/String;Lnet/minecraft/network/chat/Component;Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/world/entity/Entity;)V",(rt,self,src,pos,rot,lvl,perm,txt,disp,srv,ent)=>{const NP="net/minecraft/commands/CommandSourceStack$NamesProvider",np=rt.invokeStatic(NP,"constant","(Lnet/minecraft/network/chat/Component;)L"+NP+";",[disp]);rt.invokeSpecial(self,"net/minecraft/commands/CommandSourceStack","<init>","(Lnet/minecraft/commands/CommandSource;Lnet/minecraft/world/phys/Vec3;Lnet/minecraft/world/phys/Vec2;Lnet/minecraft/server/level/ServerLevel;Lnet/minecraft/server/permissions/PermissionSet;L"+NP+";Lnet/minecraft/server/MinecraftServer;Lnet/minecraft/world/entity/Entity;)V",[src,pos,rot,lvl,perm,np,srv,ent])}]];
// renamed 26.2 getters of the 26.3 record ClientboundUpdateAdvancementsPacket (same values, record accessor names)
for(const[o,nn,ds]of[["shouldShowAdvancements","showAdvancements","()Z"],["getRemoved","removed","()Ljava/util/Set;"],["getProgress","progress","()Ljava/util/Map;"]])__leg.push(["net/minecraft/network/protocol/game/ClientboundUpdateAdvancementsPacket",o,ds,(rt,self)=>rt.invokeVirtual(self,nn,ds,[])]);
// more 26.2 getters of packets that 26.3 turned into records (ScalableLux reads chunk packets on join, OverflowParticles particle packets)
for(const[c,o,nn,ds]of[["ClientboundLevelChunkWithLightPacket","getX","x","()I"],["ClientboundLevelChunkWithLightPacket","getZ","z","()I"],["ClientboundLevelChunkWithLightPacket","getLightData","lightData","()Lnet/minecraft/network/protocol/game/ClientboundLightUpdatePacketData;"],["ClientboundLevelChunkWithLightPacket","getChunkData","chunkData","()Lnet/minecraft/network/protocol/game/ClientboundLevelChunkPacketData;"],["ClientboundLevelParticlesPacket","getParticle","particle","()Lnet/minecraft/core/particles/ParticleOptions;"]])__leg.push(["net/minecraft/network/protocol/game/"+c,o,ds,(rt,self)=>rt.invokeVirtual(self,nn,ds,[])]);
// 26.2 VideoMode.getRefreshRate()I; 26.3 returns the same rate as a float
__leg.push(["com/mojang/blaze3d/platform/VideoMode","getRefreshRate","()I",(rt,self)=>0|Math.trunc(rt.invokeVirtual(self,"getRefreshRate","()F",[]))]);
for(const[c,n,ds,f]of __leg){if(!q._classExists(c))continue;const cd=q._resolveClassNoInit(c);if(!cd||cd.methods&&__ow.call(cd.methods,n+ds)||cd.methodDefs&&cd.methodDefs[n+ds])continue;q.addMethod(c,n,ds,__mk(f),void 0)&&__m++}}catch(__z){"undefined"!=typeof console&&console.warn&&console.warn("[mods] 26.2 member ports failed: "+__z)}
q._invalidateCaches&&q._invalidateCaches();
"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin accessor interfaces added to "+__n+" early-defined game class(es), "+__m+" accessor/invoker method(s): "+__ls.join(", ")+" | dust: targeted="+V.mixinsTargeting("net/minecraft/core/particles/DustParticleOptions").length+" native="+!!(q.nativeClasses&&q.nativeClasses.has("net/minecraft/core/particles/DustParticleOptions"))+" defined="+!!q.getDefinedClass("net/minecraft/core/particles/DustParticleOptions"))
}catch(__x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] Mixin accessor interface pass failed: "+(__x&&__x.stack||__x))}})(V,ee)