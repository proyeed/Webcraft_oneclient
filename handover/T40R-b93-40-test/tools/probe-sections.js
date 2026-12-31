()=>{const out={n:0,fails:[],ok:0};try{const rt=__minecraftEngineSite.engine.runtime;
// FRZ2 diagnostic (read-only intent): re-run compileSync on pending section updates and describe what it throws:
// full cause chain, crash report title + details (block being tesselated), JS-side shape of the thrown value.
const S=v=>{try{return v==null?null:String(rt.invokeVirtual(v,'toString','()Ljava/lang/String;',[]))}catch(e){return 'toString-err '+String(e&&e.message||e).slice(0,100)}};
const desc=(ex)=>{const chain=[];let t=ex,i=0;while(t&&i<8){const d={cls:String(t.__cls||'?'),str:S(t)};
 try{const r=rt.invokeVirtual(t,'getReport','()Lnet/minecraft/CrashReport;',[]);if(r){d.title=String(rt.invokeVirtual(r,'getTitle','()Ljava/lang/String;',[]));d.details=String(rt.invokeVirtual(r,'getDetails','()Ljava/lang/String;',[])).slice(0,6000)}}catch(e){}
 try{const st=rt.invokeVirtual(t,'getStackTrace','()[Ljava/lang/StackTraceElement;',[]);d.frames=Array.from(st||[]).slice(0,25).map(S)}catch(e){}
 if(t._jvmFrames)d.jvmFrames=String(t._jvmFrames).slice(0,800);
 if(t._culpritModId)d.culprit=String(t._culpritModId);
 chain.push(d);let c=null;try{c=rt.invokeVirtual(t,'getCause','()Ljava/lang/Throwable;',[])}catch(e){}if(!c||c===t)break;t=c;i++}return chain};
const M='net/minecraft/client/Minecraft',LR='net/minecraft/client/renderer/LevelRenderer',RS='net/minecraft/client/renderer/state/level/LevelRenderState';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);
const lr=rt.getField(mc,M,'levelRenderer','L'+LR+';');
const rs=rt.getField(lr,LR,'levelRenderState','L'+RS+';');
const list=rt.getField(rs,RS,'sectionUpdateRenderStates','Ljava/util/List;');
const va=rt.getField(lr,LR,'viewArea','Lnet/minecraft/client/renderer/ViewArea;');
const n=rt.invokeVirtual(list,'size','()I',[]);out.n=n;
for(let i=0;i<n&&out.fails.length<3;i++){const u=rt.invokeVirtual(list,'get','(I)Ljava/lang/Object;',[i]);
 const node=rt.invokeVirtual(u,'sectionNode','()J',[]);
 const sec=va?rt.invokeVirtual(va,'getRenderSection','(J)Lnet/minecraft/client/renderer/chunk/SectionRenderDispatcher$RenderSection;',[node]):null;
 const reg=rt.invokeVirtual(u,'region','()Lnet/minecraft/client/renderer/chunk/RenderSectionRegion;',[]);
 if(!sec||!reg){out.skipped=(out.skipped||0)+1;continue}
 try{rt.invokeVirtual(sec,'compileSync','(Lnet/minecraft/client/renderer/chunk/RenderSectionRegion;)V',[reg]);out.ok++}
 catch(e){let j=e;if(e&&typeof e==='object'&&!e.__cls){j=e.javaException||e.__javaException||e.cause||e}
  out.fails.push({i,node:String(node),jsType:e===null?'null':typeof e,jsCtor:e&&e.constructor&&e.constructor.name,jsMsg:String(e&&e.message||e).slice(0,300),
   jsKeys:e&&typeof e==='object'?Object.keys(e).slice(0,20):null,chain:(j&&j.__cls)?desc(j):null,stack:String(e&&e.stack||'').slice(0,1500)})}}
}catch(e){out.err=String(e&&(e.stack||e.message)||e).slice(0,800)}
try{console.info('[FRZ2-diag] '+JSON.stringify(out).slice(0,30000))}catch(e){}return out}
