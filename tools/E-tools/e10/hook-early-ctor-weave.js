// E-early-ctor-weave (E10): a game class the engine made before Mixin armed keeps its unwoven constructor, so a mixin that
// wraps or redirects a call inside that constructor never runs (Lithium's PathfindingContextMixin: getWorldIfNonNull /
// getBlockPosIfNonNull around mob.level() / mob.blockPosition(), so BlockStateBaseMixin's new PathfindingContext(view, null)
// threw a caught NullPointerException per block state). For each such class, and each constructor that Mixin changes,
// run Mixin's woven constructor: the methods Mixin added to the class (handlers, MixinExtras bridges) are put in, the
// woven body becomes the class's constructor here, and the engine's constructor is handed over to it (its hook slot).
// A constructor that already is the woven one, or that Mixin does not change, is left as it is. Rechecked every 10 s for
// 30 min, for classes whose mixin bytes are not readable yet when Mixin arms.
((V,q,parse)=>{try{if(!q||q.__e10)return;q.__e10=1;const E=q._engine;if(!E||typeof E.redirect!=="function"||typeof E.isTable!=="function")return;
const ow=Object.prototype.hasOwnProperty,seen=new Map,INJ=/(WrapOperation|Redirect|ModifyArgs?|ModifyExpressionValue|ModifyReturnValue|WrapWithCondition|ModifyConstant|ModifyVariable|injection\/Inject);?$/;
const same=(a,b)=>{if(!a||!b||a.length!==b.length)return!1;for(let i=0;i<a.length;i++)if(a[i]!==b[i])return!1;return!0};
const planned=key=>{const M=E.mixins;if(!M)return!1;if(M.bytecodeOnly&&ow.call(M.bytecodeOnly,key))return!0;for(const l of [M.whole,M.unhooked])if(Array.isArray(l)&&l.indexOf(key)>=0)return!0;for(const l of [M.placed,M.left])if(Array.isArray(l)&&l.some(x=>x&&x[0]===key))return!0;return!1};
const byKey=c=>{const m=new Map;for(const x of c.methods||[])m.set(x.name+x.descriptor,x);return m};
// does a mixin of this class inject into one of its constructors (method = "<init>...")
const ctorMixin=t=>{for(const mx of V.mixinsTargeting(t)){let c=null;try{const b=V.classBytes(mx);c=b?parse(b):null}catch(x){}if(!c)return null;
for(const m of c.methods||[])for(const a of m.annotations||[]){const ty=String(a&&(a.type||a.internalName)||"");if(!INJ.test(ty))continue;
const v=a.values&&a.values.method,ms=Array.isArray(v)?v:v!=null?[v]:[];if(ms.some(s=>String(s).startsWith("<init>")))return!0}}return!1};
const one=t=>{if(seen.get(t)===2)return;let d=null;try{d=q._resolveClassNoInit(t)}catch(x){}if(!d||d.isNative||!d.methodDefs)return;
const cm=ctorMixin(t);if(cm===null){seen.set(t,1);return}if(!cm){seen.set(t,2);return}
const raw=E.classBytes(t)||E.officialBytes(t);if(!raw)return;const out=V.transform(t,raw);if(!out||out===raw){seen.set(t,2);return}
const P=parse(out),plain=byKey(parse(raw));if(!P)return;
const src=Object.assign(Object.create(d),{parsed:P,cp:P.cp,bootstrapMethods:P.bootstrapMethods}),todo=[];
for(const m of P.methods||[]){if(m.name!=="<init>"||!m.code)continue;const k=m.name+m.descriptor,cur=d.methodDefs[k],pl=plain.get(k);
if(!cur||!pl||!pl.code)continue;if(same(m.code.bytes,pl.code.bytes))continue;/* Mixin does not change this constructor */
if(!(cur.code&&same(cur.code.bytes,pl.code.bytes)))continue;/* already woven or split here: only the unwoven constructor is taken */
if(d.methodDefs["web$own$"+k]||planned(t+"."+k))continue;
todo.push([k,m])}
seen.set(t,2);if(!todo.length)return;
let added=0;for(const f of P.fields||[])if(!(d.fields&&ow.call(d.fields,f.name))&&!(d.instanceFieldDefs||[]).some(x=>x.name===f.name)&&!(d.staticFields&&ow.call(d.staticFields,f.name)))q.addField(t,f,void 0);
for(const m of P.methods||[]){const k=m.name+m.descriptor;if(!m.code||m.name==="<init>"||m.name==="<clinit>"||d.methodDefs[k]||d.methods&&ow.call(d.methods,k))continue;
const md=Object.assign({},m,{_source:src}),fn=q.compileMethod(src,md);fn&&(q.addMethod(t,m.name,m.descriptor,fn,void 0)||(d.methods[k]=fn))&&(d.methodDefs[k]=md,added++)}
const keys=[];for(const[k,m]of todo){d.methodDefs[k]=Object.assign({},m,{_source:src});d.methods&&ow.call(d.methods,k)&&delete d.methods[k];keys.push(k)}
const hooked=E.redirect(t,keys);q._invalidateCaches&&q._invalidateCaches(!1);
"undefined"!=typeof console&&console.info&&console.info("[E-010] "+t+": Mixin's constructor"+(keys.length>1?"s":"")+" "+keys.join(", ")+" run here ("+added+" added method(s); engine hook "+(hooked===keys.length?"taken":hooked+" of "+keys.length)+"); the class was made before Mixin armed")};
const all=()=>{for(const t of V.targets){try{if(!q.isAuthProtectedClass(t)&&E.isTable(t))one(t)}catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[E-010] "+t+": "+(x&&(x.detailMessage||x.message)||x))}}};
all();if("function"==typeof setInterval){let k=0;const iv=setInterval(()=>{all();++k>180&&clearInterval(iv)},1e4)}}
catch(__x){"undefined"!=typeof console&&console.warn&&console.warn("[E-010] install failed: "+(__x&&__x.stack||__x))}})
