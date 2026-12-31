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
let d=q.getDefinedClass(t)||(q.nativeClasses&&q.nativeClasses.has(t)||q._engine&&q._engine.isTable&&q._engine.isTable(t)?q._resolveClassNoInit(t):null);if(!d)return!1;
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
// Accessor targets that are not defined yet at arm time (JS-bridge classes that js_bridge registers later, such as
// DustParticleOptions) get the same pass once they exist: checked every 2 s for 3 minutes.
try{const __late=new Set;for(const t of V.targets)if(!q.isAuthProtectedClass(t)&&!q.getDefinedClass(t)&&!(q.nativeClasses&&q.nativeClasses.has(t))&&!(q._engine&&q._engine.isTable&&q._engine.isTable(t)))__late.add(t);
if(__late.size&&"function"==typeof setInterval){let k=0;const iv=setInterval(()=>{try{for(const t of[...__late]){if(!q.getDefinedClass(t)&&!(q.nativeClasses&&q.nativeClasses.has(t)))continue;__late.delete(t);const n0=__n;__one(t);__n>n0&&"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin accessor interface added late to "+t);q._invalidateCaches&&q._invalidateCaches()}}catch(x){}(++k>90||!__late.size)&&clearInterval(iv)},2e3)}
"undefined"!=typeof console&&console.info&&console.info("[mods] accessor targets not defined at arm time: "+__late.size+(__late.has("net/minecraft/core/particles/DustParticleOptions")?" (incl. DustParticleOptions)":""))}catch(x){}
// Class mixins that add interfaces (duck interfaces such as EntityCulling's EntityRendererInter) on the same early-defined
// classes: Mixin's own output for the class is produced once (V.transform on the class bytes) and the interfaces, fields and
// methods it added that the defined class lacks are installed from that output.
let __dk=0,__dm=0,__dc=0,__im=0,__fi=0;const __du=[],__iu=[],__iv=[],__fu=[];
for(const t of __ts){try{if(q.isAuthProtectedClass(t))continue;const d=q.getDefinedClass(t)||(q.nativeClasses&&q.nativeClasses.has(t)||q._engine&&q._engine.isTable&&q._engine.isTable(t)?q._resolveClassNoInit(t):null);if(!d||d.isNative)continue;
let want=!1;for(const mx of V.mixinsTargeting(t)){const b=V.classBytes(mx),c=b?Qa(b):null;if(c&&0==(512&c.accessFlags)){want=!0;break}}if(!want)continue;
const E=q._engine,raw=E&&(E.classBytes(t)||E.officialBytes(t));if(!raw)continue;const out=V.transform(t,raw);if(!out||out===raw)continue;const P=Qa(out);if(!P)continue;__dc++;
for(const i of P.interfaces||[])(d.interfaces||[]).includes(i)||(q.addInterface(t,i,void 0)||(d.interfaces||(d.interfaces=[])).push(i),__dk++);
for(const f of P.fields||[])0==(8&f.accessFlags)&&q.addField(t,f,void 0);
const src=Object.assign(Object.create(d),{parsed:P,cp:P.cp,bootstrapMethods:P.bootstrapMethods});
for(const m of P.methods||[]){const key=m.name+m.descriptor;if(!m.code||"<init>"===m.name||"<clinit>"===m.name||d.methods&&__ow.call(d.methods,key)||d.methodDefs&&d.methodDefs[key])continue;const md=Object.assign({},m,{_source:src}),fn=q.compileMethod(src,md);fn&&q.addMethod(t,m.name,m.descriptor,fn,void 0)&&(__dm++,__du.length<30&&__du.push(t.slice(t.lastIndexOf("/")+1)+"."+m.name))}
// E5: injectors (@Inject, @WrapMethod, @Redirect, ...) that Mixin merged into methods the early class already has. Mixin's
// output changes those method bodies; the pass above only added new methods, so the merged bodies were dropped (PolyCompose's
// Mixin_GuiRendererKeptMeshes on GuiRenderer.render/executeDraw/addElementToMesh/prepare). A method whose instruction length
// changed in Mixin's output is compiled from that output and replaces the old body, as the class would be defined on desktop.
// A method that Webcraft implements in JS (not compiled from bytecode) is left as it is and logged: there is no bytecode to merge into.
{const R=Qa(raw),rl=new Map,cl=c=>{if(!c)return-1;const b=c.bytes||c.code||c;return b&&b.length|0};for(const m of R&&R.methods||[])rl.set(m.name+m.descriptor,cl(m.code));
// only methods that a class mixin's injector annotation names as its target (method = "render", "executeDraw(L...;)V", ...)
// shortcut: only GuiRenderer and GuiRenderState (PolyCompose kept meshes / stacking) get merged bodies for now; all of client/gui broke Screen (fabric-screen-api "not been correctly initialised", E-mp-m4). Merging into every early class
// (1,654 methods in E-c9-m3) made Minecraft construction fail with "Adding duplicate key ResourceKey[minecraft:recipe_serializer /
// minecraft:crafting_shaped]", because some early classes' defined methods are Webcraft's own versions. Widen once that is sorted out per class.
const __gui="net/minecraft/client/gui/render/GuiRenderer"===t||"net/minecraft/client/gui/render/state/GuiRenderState"===t;
const tn=new Set,ir=/mixin\/injection\/(Inject|Redirect|ModifyArg|ModifyArgs|ModifyVariable|ModifyConstant)|mixinextras\/injector\//;
for(const mx of V.mixinsTargeting(t)){if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0!=(512&c.accessFlags))continue;
for(const mm of c.methods||[])for(const a of mm.annotations||[]){if(!ir.test(String(a&&(a.type||a.internalName)||"")))continue;const v=a.values&&a.values.method;for(let s of[].concat(v||[])){s=String(s||"");const i=s.indexOf(";")>=0&&s.indexOf("(")>s.indexOf(";")?s.lastIndexOf(";",s.indexOf("("))+1:0;s=s.slice(i);const p=s.indexOf("(");tn.add(p>=0?s.slice(0,p):s)}}}
for(const m of P.methods||[]){const key=m.name+m.descriptor;if(!__gui||!m.code||"<init>"===m.name||"<clinit>"===m.name||!tn.has(m.name)||!rl.has(key)||rl.get(key)===cl(m.code))continue;
const cur=d.methods&&__ow.call(d.methods,key)?d.methods[key]:null;if(cur&&!cur.__isCompiled){__iv.push(t.slice(t.lastIndexOf("/")+1)+"."+m.name);continue}
const fn=q.compileMethod(src,Object.assign({},m,{_source:src}));fn&&q.overwriteMethod(t,m.name,m.descriptor,fn,void 0)&&(__im++,__iu.length<40&&__iu.push(t.slice(t.lastIndexOf("/")+1)+"."+m.name))}}
// E5: mixin field initializers on the early class (lithium's EntityMixin vicinityCache = new VicinityCache()). Mixin merges them into
// the target's constructors; the class was defined before that, so they are registered here the way js_bridge registers them for
// its own classes (the mixin's <init>()V, compiled with the mixin class, run once per object under the same __mxInit_<mixin> key).
for(const mx of V.mixinsTargeting(t)){try{if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b0=V.classBytes(mx),c0=b0?Qa(b0):null;if(!c0||0!=(512&c0.accessFlags)||!(c0.fields||[]).some(f=>0==(8&f.accessFlags)))continue;
// The mixin class itself is never resolved as a class (that loads it directly and Mixin then leaves it out: 950 left out in E-fc9-k2).
// Its <init>()V is compiled from the parsed mixin bytes; only mixins that extend Object, so the super call runs Object.<init>.
if("java/lang/Object"!==c0.superName)continue;const mc={name:mx,superName:c0.superName,interfaces:c0.interfaces||[],accessFlags:c0.accessFlags,parsed:c0,cp:c0.cp,bootstrapMethods:c0.bootstrapMethods,methods:{},methodDefs:{},fields:{},staticFields:{},initState:2},
h=(c0.methods||[]).find(m=>"<init>"===m.name&&"()V"===m.descriptor),hl=h&&h.code?cl(h.code):0;h&&(h._source=mc);
if(!h||hl<=5||"function"==typeof q.isMixinFieldInitializer&&!q.isMixinFieldInitializer(h))continue;const k="__mxInit_"+mx;let f=null;
const init=function(rt,o){o&&!o[k]&&(o[k]=!0,(f=f||q.compileMethod(mc,h))&&f(rt,[o]))};(d._mixinFieldInits||(d._mixinFieldInits=[])).push(init);__fi++,__fu.length<30&&__fu.push(t.slice(t.lastIndexOf("/")+1)+"<-"+mx.slice(mx.lastIndexOf("/")+1))}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] field-init pass for "+mx+" failed: "+x)}}
}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] duck-interface pass for "+t+" failed: "+x)}}
"undefined"!=typeof console&&console.info&&console.info("[mods] E5 early classes: injectors merged into "+__im+" existing method(s): "+__iu.join(", ")+(__iv.length?" | JS-implemented, not merged: "+__iv.join(", "):"")+" | mixin field initializers registered: "+__fi+" ("+__fu.join(", ")+")");
// Class mixins (duck interfaces with their own methods and @Unique fields, e.g. Polytone's ItemMixin implements IPolytoneItem)
// on JS-bridge game classes: those classes never pass through Mixin, so the mixin's interfaces and its own non-injector,
// non-shadow methods are installed on the bridge class, compiled from the mixin's bytecode the way Mixin would merge them.
// Field reads/writes in that code resolve to the target through the translator's mixin-target mapping; on bridge objects an
// unset @Unique field reads as its Java default.
let __nk=0,__nm=0;const __nu=[];
const __inj=/mixin\/(injection\/(Inject|Redirect|ModifyArg|ModifyArgs|ModifyVariable|ModifyConstant)|Shadow|Overwrite)|mixinextras\/injector\//;
// Engine table classes that have no class bytes (Item, BlockItem, ...) are defined from the engine table, so Mixin never
// transforms them either; they get the same treatment, with the mixin's non-static fields added to the class.
const __nob=t=>{const E=q._engine;return!!(E&&E.isTable&&E.isTable(t))&&!E.classBytes(t)&&!E.officialBytes(t)};
// shortcut: also any defined target that still lacks a class mixin's interfaces after Mixin ran (E-b8: Item has class bytes,
// yet Polytone's ItemMixin interface is missing and no failure is logged); upgrade to finding why Mixin skipped it.
const __nat=t=>{try{if(q.isAuthProtectedClass(t))return;const nat=q.nativeClasses&&q.nativeClasses.get(t),d=nat||q.getDefinedClass(t)||(__nob(t)?q._resolveClassNoInit(t):null);if(!d)return;
for(const mx of V.mixinsTargeting(t)){if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0!=(512&c.accessFlags))continue;
const add=(c.interfaces||[]).filter(i=>!(d.interfaces||[]).includes(i));if(!add.length)continue;
const src=Object.assign(Object.create(d),{name:mx,parsed:c,cp:c.cp,bootstrapMethods:c.bootstrapMethods,methodDefs:{}});
for(const m of c.methods||[]){if(!m.code||"<init>"===m.name||"<clinit>"===m.name||0!=(8&m.accessFlags))continue;if((m.annotations||[]).some(a=>__inj.test(String(a&&(a.type||a.internalName)||""))))continue;const key=m.name+m.descriptor;if(d.methods&&__ow.call(d.methods,key))continue;
const md=Object.assign({},m,{_source:src}),fn=q.compileMethod(src,md);fn&&(q.addMethod(t,m.name,m.descriptor,fn,void 0)||(d.methods[key]=fn))&&(__nm++,__nu.length<30&&__nu.push(t.slice(t.lastIndexOf("/")+1)+"."+m.name))}
if(!nat)for(const f of c.fields||[])0==(8&f.accessFlags)&&q.addField(t,f,void 0);
for(const i of add)q.addInterface(t,i,void 0)||(d.interfaces||(d.interfaces=[])).push(i),__nk++}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] bridge class-mixin pass for "+t+" failed: "+x)}};
if(q.nativeClasses)for(const t of q.nativeClasses.keys())__nat(t);
for(const t of __ts)q.nativeClasses&&q.nativeClasses.has(t)||__nat(t);
"undefined"!=typeof console&&console.info&&console.info("[mods] Class mixins on JS-bridge classes: "+__nk+" interface(s), "+__nm+" method(s): "+__nu.join(", "));
try{for(const t of["net/minecraft/world/item/Item","net/minecraft/world/item/BlockItem"]){const d=q.getDefinedClass(t)||q._resolveClassNoInit(t);console.info("[mods] E-diag "+t+": eng="+(d&&d._eng)+" native="+!!(d&&d.isNative)+" table="+!!(q._engine&&q._engine.isTable&&q._engine.isTable(t))+" inTs="+__ts.has(t)+" super="+(d&&d.superName)+" ifaces="+JSON.stringify(d&&d.interfaces)+" mixins="+JSON.stringify(V.mixinsTargeting(t)))}}catch(x){console.warn("[mods] E-diag failed "+x)}
try{for(const t of["net/minecraft/client/renderer/entity/EntityRenderer","net/minecraft/world/entity/Entity"]){const d=q.getDefinedClass(t)||q._resolveClassNoInit(t),ks=Object.keys(d&&d.methodDefs||{}).filter(k=>k.indexOf("$")>0||k.startsWith("entityCulling"));console.info("[mods] E-diag "+t+": eng="+(d&&d._eng)+" ifaces="+JSON.stringify(d&&d.interfaces)+" modMethods="+ks.length+" "+ks.slice(0,8).join(","))}}catch(x){console.warn("[mods] E-diag failed "+x)}
"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin duck interfaces on early-defined classes: "+__dk+" interface(s), "+__dm+" method(s) in "+__dc+" class(es): "+__du.join(", "));
// JS-bridge classes that js_bridge defines later from its nativeDefs specs (DustParticleOptions keeps color as this._color):
// the accessor interface and its bodies go into the spec, so the class is defined with them.
let __bn=0;try{const ND=q.__bridgeCtx&&q.__bridgeCtx.nativeDefs;if(ND)for(const k of Object.keys(ND)){if(q.getDefinedClass(k))continue;const sp=ND[k];if(!sp||"object"!=typeof sp)continue;
for(const mx of V.mixinsTargeting(k)){if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0==(512&c.accessFlags))continue;
const ms=sp.methods||(sp.methods={});let any=!1;for(const md of c.methods||[]){const aa=__an(md,/mixin\/gen\/Accessor;?$/);if(!aa||0!=(8&md.accessFlags))continue;const ds=md.descriptor,ret=ds.slice(ds.indexOf(")")+1);let nm=__val(aa),mm=/^(?:[\w]+\$)?(get|is|set)([A-Z].*)$/.exec(md.name);nm=nm||(mm?__low(mm[2]):null);if(!nm)continue;const sl="_"+nm,key=md.name+ds;if(__ow.call(ms,key))continue;
ms[key]="V"===ret?function(v){this[sl]=v}:function(){return this[sl]};any=!0}
any&&((sp.interfaces||(sp.interfaces=[])).indexOf(mx)<0&&sp.interfaces.push(mx),__bn++,__ls.length<40&&__ls.push(k.slice(k.lastIndexOf("/")+1)+"<-"+mx.slice(mx.lastIndexOf("/")+1)+"(bridge)"))}}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] bridge accessor pass failed: "+x)}
// 26.2 KeyMapping(String, Type.KEYSYM, glfwKeyCode, Category): 26.3 has the same descriptor but KEYBOARD keys are SDL scancodes,
// and Webcraft aliases KEYSYM to KEYBOARD. A 26.2 mod (minecraft dependency without 26.3) therefore passes a GLFW key code;
// it is converted with D's legacy GLFW->scancode table (webcraftLegacyScancode, GLFW_KEY_UNKNOWN -1 -> scancode 0 = UNKNOWN),
// the same conversion D's shim does for the String-category constructor. Without it wWaypoints' unbound keys (-1) make
// KeyMapping.setAll -> InputConstants.isKeyDown(-1) throw IndexOutOfBounds in MouseHandler.grabMouse on world join.
try{const KM="net/minecraft/client/KeyMapping",TY="com/mojang/blaze3d/platform/InputConstants$Type",C4="(Ljava/lang/String;L"+TY+";ILnet/minecraft/client/KeyMapping$Category;)V",C5="(Ljava/lang/String;L"+TY+";ILnet/minecraft/client/KeyMapping$Category;I)V",
__old=id=>{try{const L=q._modLoader,r=L&&L.byId&&L.byId.get(id);let j=r&&r.json,dep=j&&j.depends&&j.depends.minecraft;for(let x=r;!dep&&x&&x.parent;x=x.parent)dep=x.parent.json&&x.parent.json.depends&&x.parent.json.depends.minecraft;dep=Array.isArray(dep)?dep.join(" "):String(dep||"");return!!dep&&dep.indexOf("26.3")<0&&/26\.[0-2]/.test(dep)}catch(x){return!1}};
const KH="net/fabricmc/fabric/api/client/keymapping/v1/KeyMappingHelper",KD="(L"+KM+";)L"+KM+";",KK="Lcom/mojang/blaze3d/platform/InputConstants$Key;";
// the mod is named by the mapping's translation key (key.<modid>.<name>), as Fabric registers it
// The same conversion at construction, for mappings that never pass Fabric's helper (constructed by the mod, added elsewhere).
// A converted mapping is marked so the helper does not convert it twice.
// which mod builds the mapping: the mod whose code is running (Webcraft's currentModId), else the key's own name (key.<modid>.x or <modid>.key.x)
const __isOld=(rt,n)=>{const cm=rt.currentModId;if(cm)return __old(cm);const p=String(n||"").split(".");for(const id of[p[1],p[0]])if(id&&"key"!==id&&__old(id))return!0;return!1};
// (String,int,Category) is the KEYBOARD form; it is converted here and marked so the delegated 4-argument constructor does not convert again
const C3="(Ljava/lang/String;ILnet/minecraft/client/KeyMapping$Category;)V",__js=(rt,nm)=>null==nm?"":"string"==typeof nm?nm:rt.asJsString?String(rt.asJsString(nm)):String(nm);
if("function"==typeof webcraftLegacyScancode&&q._classExists(KM))q.patchMethod(KM,"<init>",C3,o=>o?__mk((rt,self,nm,code,cat)=>{let c2=code;try{const n=__js(rt,nm),ol=__isOld(rt,n);ol&&(c2=webcraftLegacyScancode(code));(c2!==code||code<0)&&"undefined"!=typeof console&&console.info&&console.info("[mods] 26.2 key code "+code+" -> "+c2+" for "+n+" (ctor3, legacy="+ol+")")}catch(x){}try{self&&(self.__e2KeyConv=!0)}catch(x){}return o(rt,[self,nm,c2,cat])}):null,void 0)&&__m++;
if("function"==typeof webcraftLegacyScancode&&q._classExists(KM))for(const ds of[C4,C5])q.patchMethod(KM,"<init>",ds,o=>o?__mk((rt,self,nm,ty,code,...rest)=>{let c2=code;if(self&&self.__e2KeyConv)return o(rt,[self,nm,ty,code,...rest]);try{code<0&&"undefined"!=typeof console&&console.info&&console.info("[mods] KeyMapping "+__js(rt,nm)+" built with key code "+code);const n=null==nm?"":"string"==typeof nm?nm:rt.asJsString?String(rt.asJsString(nm)):String(nm);__isOld(rt,n)&&ty===rt.getStatic(TY,"KEYBOARD","L"+TY+";")&&(c2=webcraftLegacyScancode(code),"undefined"!=typeof console&&console.info&&c2!==code&&console.info("[mods] 26.2 key code "+code+" -> scancode "+c2+" for "+n+" (ctor)"))}catch(x){}const r=o(rt,[self,nm,ty,c2,...rest]);try{self&&(self.__e2KeyConv=!0)}catch(x){}return r}):null,void 0)&&__m++;
if("function"==typeof webcraftLegacyScancode&&q._classExists(KH)&&q._resolveClassNoInit(KH))q.patchMethod(KH,"registerKeyMapping",KD,o=>o?__mk((rt,km)=>{try{const nm=__js(rt,rt.invokeVirtual(km,"getName","()Ljava/lang/String;",[])||"");if(__isOld(rt,nm)&&!(km&&km.__e2KeyConv)){km&&(km.__e2KeyConv=!0);const kb=rt.getStatic(TY,"KEYBOARD","L"+TY+";");for(const f of["key","defaultKey"]){const k=rt.getField(km,KM,f,KK);if(k&&rt.invokeVirtual(k,"getType","()L"+TY+";",[])===kb){const v=rt.invokeVirtual(k,"getValue","()I",[]),sc=webcraftLegacyScancode(v);sc!==v&&(rt.putField(km,KM,f,KK,rt.invokeVirtual(kb,"getOrCreate","(I)"+KK,[sc])),"undefined"!=typeof console&&console.info&&console.info("[mods] 26.2 key code "+v+" -> scancode "+sc+" for "+nm+" ("+f+")"))}}}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] legacy key code for a KeyMapping failed: "+x)}return o(rt,[km])}):null,void 0)&&__m++}catch(__k){"undefined"!=typeof console&&console.warn&&console.warn("[mods] KeyMapping legacy key port failed: "+__k)}
// a JS-bridge class registered after this pass gets the same treatment when it is registered
if("function"==typeof q.registerNativeClass&&!q.__kiroAccessorWrap){const __rn=q.registerNativeClass;q.__kiroAccessorWrap=!0;q.registerNativeClass=function(nm,sp){try{const k=String(nm||"").replace(/\./g,"/");if(sp&&"object"==typeof sp)for(const mx of V.mixinsTargeting(k)){if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0==(512&c.accessFlags))continue;
const ms=sp.methods||(sp.methods={});let any=!1;for(const md of c.methods||[]){const aa=__an(md,/mixin\/gen\/Accessor;?$/);if(!aa||0!=(8&md.accessFlags))continue;const ds=md.descriptor,ret=ds.slice(ds.indexOf(")")+1);let fnm=__val(aa),mm=/^(?:[\w]+\$)?(get|is|set)([A-Z].*)$/.exec(md.name);fnm=fnm||(mm?__low(mm[2]):null);if(!fnm)continue;const sl=sp.fields&&__ow.call(sp.fields,fnm)?fnm:"_"+fnm,key=md.name+ds;if(__ow.call(ms,key))continue;
ms[key]="V"===ret?function(v){this[sl]=v}:function(){return this[sl]};any=!0}
any&&(sp.interfaces=(sp.interfaces||[]).concat(sp.interfaces&&sp.interfaces.indexOf(mx)>=0?[]:[mx]),"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin accessor "+mx+" added to JS-bridge class "+k))}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] bridge accessor for "+nm+" failed: "+x)}const __r=__rn.apply(this,arguments);try{__nat(String(nm||"").replace(/\./g,"/"))}catch(x){}return __r}}
// js_bridge writes its class specs into nativeDefs (Wt.nativeDefs[name]=spec) before registering them. For every accessor-interface
// target named in the mods' mixin configs that is not defined yet, a setter on that slot puts the accessor into the spec as it arrives.
try{const ND=q.__bridgeCtx&&q.__bridgeCtx.nativeDefs,L=q._modLoader,seen=new Set;let nd=0;
const inj=(k,sp)=>{try{if(!sp||"object"!=typeof sp)return;for(const mx of V.mixinsTargeting(k)){if(__dr.some(x=>x===mx||mx.endsWith("/"+x)||x.endsWith("/"+mx)))continue;const b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0==(512&c.accessFlags))continue;const ms=sp.methods||(sp.methods={});let any=!1;
for(const md of c.methods||[]){const aa=__an(md,/mixin\/gen\/Accessor;?$/);if(!aa||0!=(8&md.accessFlags))continue;const ds=md.descriptor,ret=ds.slice(ds.indexOf(")")+1);let fnm=__val(aa),mm=/^(?:[\w]+\$)?(get|is|set)([A-Z].*)$/.exec(md.name);fnm=fnm||(mm?__low(mm[2]):null);if(!fnm)continue;const sl=sp.fields&&__ow.call(sp.fields,fnm)?fnm:"_"+fnm,key=md.name+ds;if(__ow.call(ms,key))continue;ms[key]="V"===ret?function(v){this[sl]=v}:function(){return this[sl]};any=!0}
any&&((sp.interfaces||(sp.interfaces=[])).indexOf(mx)<0&&sp.interfaces.push(mx),"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin accessor "+mx+" put into JS-bridge spec "+k))}}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] bridge spec accessor for "+k+" failed: "+x)}};
if(ND&&L&&L.mods)for(const mod of L.mods){const js=mod&&mod.json;let cs=js&&js.mixins;if(!cs)continue;Array.isArray(cs)||(cs=[cs]);for(let cf of cs){cf=cf&&"object"==typeof cf?cf.config:cf;if(!cf||seen.has(cf))continue;seen.add(cf);let j=null;try{const by=q.getResourceBytes(cf);j=by?JSON.parse(new TextDecoder().decode(by).replace(/,\s*([\]}])/g,"$1")):null}catch(x){}if(!j)continue;
const pk=String(j.package||"").replace(/\./g,"/");for(const nmx of[].concat(j.mixins||[],j.client||[])){const mx=(pk?pk+"/":"")+String(nmx).replace(/\./g,"/"),b=V.classBytes(mx),c=b?Qa(b):null;if(!c||0==(512&c.accessFlags))continue;
for(const an of c.annotations||[]){if(!an||"Lorg/spongepowered/asm/mixin/Mixin;"!==an.type&&"org/spongepowered/asm/mixin/Mixin"!==an.internalName||!an.values)continue;for(let tg of[].concat(an.values.value||[],an.values.targets||[])){tg=String(tg&&tg.className||tg||"").replace(/\./g,"/").replace(/^L|;$/g,"");if(!tg||q.getDefinedClass(tg)||__ow.call(ND,tg)||__ts.has(tg))continue;
let cur;Object.defineProperty(ND,tg,{configurable:!0,enumerable:!0,get(){return cur},set(v){inj(tg,v);cur=v}});nd++}}}}}
"undefined"!=typeof console&&console.info&&console.info("[mods] JS-bridge accessor slots watched: "+nd)}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] bridge slot pass failed: "+x)}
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
// 26.2 GpuDevice.precompilePipeline(RenderPipeline)CompiledRenderPipeline: compile the pipeline with the game's shader source and cache it.
//   26.3 does the same through RenderSystem.getCompiledPipelineNullable (current PipelineCache.get -> device.compilePipeline(p, shaderSource,
//   backgroundExecutor).join().finishCompile(), cached). Called by WalksyLib (WLGpu.pipeline, every WalksyLib draw) and PolyCompose
//   (GpuWarmup). E-fc3: `frame attempt 39 failed ... java.lang.Error: .../FrontendGpuDevice.precompilePipeline(...)` stopped the frames.
__leg.push(["com/mojang/renderpearl/frontend/FrontendGpuDevice","precompilePipeline","(Lcom/mojang/renderpearl/api/pipeline/RenderPipeline;)Lcom/mojang/renderpearl/api/pipeline/CompiledRenderPipeline;",(rt,self,p)=>rt.invokeStatic("com/mojang/blaze3d/systems/RenderSystem","getCompiledPipelineNullable","(Lcom/mojang/renderpearl/api/pipeline/RenderPipeline;)Lcom/mojang/renderpearl/api/pipeline/CompiledRenderPipeline;",[p])]);
// E4 (E-fg1): a pipeline whose shader fails to compile must not throw here. 26.2's precompilePipeline logged "Couldn't compile
//   program" and returned an invalid pipeline. 26.3 represents a failed compile as null (CompiledRenderPipeline$Pending.NULL
//   finishes to null), and getCompiledPipelineNullable returns exactly that. The 17:36 version used getCompiledPipeline, which throws
//   IllegalStateException "Failed to find or load pipeline walksylib:pipeline/blur" -> ReportedException: Render Frame.
for(const[c,n,ds,f]of __leg){if(!q._classExists(c))continue;const cd=q._resolveClassNoInit(c);if(!cd||cd.methods&&__ow.call(cd.methods,n+ds)||cd.methodDefs&&cd.methodDefs[n+ds])continue;q.addMethod(c,n,ds,__mk(f),void 0)&&__m++}}catch(__z){"undefined"!=typeof console&&console.warn&&console.warn("[mods] 26.2 member ports failed: "+__z)}
q._invalidateCaches&&q._invalidateCaches();
"undefined"!=typeof console&&console.info&&console.info("[mods] Mixin accessor interfaces added to "+__n+" early-defined game class(es), "+__m+" accessor/invoker method(s): "+__ls.join(", ")+" | dust: targeted="+V.mixinsTargeting("net/minecraft/core/particles/DustParticleOptions").length+" native="+!!(q.nativeClasses&&q.nativeClasses.has("net/minecraft/core/particles/DustParticleOptions"))+" defined="+!!q.getDefinedClass("net/minecraft/core/particles/DustParticleOptions")+" bridgeCtx="+!!q.__bridgeCtx+" inDefs="+!!(q.__bridgeCtx&&q.__bridgeCtx.nativeDefs&&q.__bridgeCtx.nativeDefs["net/minecraft/core/particles/DustParticleOptions"])+" bridged="+__bn)
}catch(__x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] Mixin accessor interface pass failed: "+(__x&&__x.stack||__x))}})(V,ee)