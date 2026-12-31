()=>{const out={tried:0,ok:0,fails:[]};try{const rt=__minecraftEngineSite.engine.runtime;
// FRZ2 diagnostic: compile every section of the view area (lobby scene level) once with the live SectionCompiler and
// describe the first failures: full getCause() chain, crash report title + details (block being tesselated).
const S=v=>{try{return v==null?null:String(rt.invokeVirtual(v,'toString','()Ljava/lang/String;',[]))}catch(e){return 'toString-err '+String(e&&e.message||e).slice(0,100)}};
const desc=(ex)=>{const chain=[];let t=ex,i=0;while(t&&i<8){const d={cls:String(t.__cls||'?'),str:S(t)};
 try{const r=rt.invokeVirtual(t,'getReport','()Lnet/minecraft/CrashReport;',[]);if(r){d.title=String(rt.invokeVirtual(r,'getTitle','()Ljava/lang/String;',[]));d.details=String(rt.invokeVirtual(r,'getDetails','()Ljava/lang/String;',[])).slice(0,5000)}}catch(e){}
 try{const st=rt.invokeVirtual(t,'getStackTrace','()[Ljava/lang/StackTraceElement;',[]);d.frames=Array.from(st||[]).slice(0,30).map(S)}catch(e){}
 if(t._jvmFrames)d.jvmFrames=String(t._jvmFrames).slice(0,1500);if(t._culpritModId)d.culprit=String(t._culpritModId);
 chain.push(d);let c=null;try{c=rt.invokeVirtual(t,'getCause','()Ljava/lang/Throwable;',[])}catch(e){}if(!c||c===t)break;t=c;i++}return chain};
const M='net/minecraft/client/Minecraft',LR='net/minecraft/client/renderer/LevelRenderer',SRD='net/minecraft/client/renderer/chunk/SectionRenderDispatcher',RSn=SRD+'$RenderSection';
const mc=rt.invokeStatic(M,'getInstance','()L'+M+';',[]);
const lr=rt.getField(mc,M,'levelRenderer','L'+LR+';');
let lvl=null;try{lvl=rt.getStatic('org/polyfrost/polyplus/client/lobby/LobbyScene','sceneLevel','Lnet/minecraft/client/multiplayer/ClientLevel;')}catch(e){out.lvlErr=String(e&&e.message||e).slice(0,120)}
if(!lvl)lvl=rt.getField(lr,LR,'level','Lnet/minecraft/client/multiplayer/ClientLevel;');
out.level=!!lvl;
const d=rt.invokeVirtual(lr,'sectionRenderDispatcher','()L'+SRD+';',[]);
const comp=rt.getField(d,SRD,'sectionCompiler','Lnet/minecraft/client/renderer/chunk/SectionCompiler;');
const pack=rt.getField(d,SRD,'fixedBuffers','Lnet/minecraft/client/renderer/SectionBufferBuilderPack;');
let cx0=0,cz0=0,cy0=4;try{const it=rt.invokeVirtual(rt.invokeVirtual(lvl,'entitiesForRendering','()Ljava/lang/Iterable;',[]),'iterator','()Ljava/util/Iterator;',[]);if(rt.invokeVirtual(it,'hasNext','()Z',[])){const en=rt.invokeVirtual(it,'next','()Ljava/lang/Object;',[]);const bp=rt.invokeVirtual(en,'blockPosition','()Lnet/minecraft/core/BlockPos;',[]);cx0=rt.invokeVirtual(bp,'getX','()I',[])>>4;cy0=rt.invokeVirtual(bp,'getY','()I',[])>>4;cz0=rt.invokeVirtual(bp,'getZ','()I',[])>>4;out.center=[cx0,cy0,cz0]}}catch(e){out.centerErr=String(e&&e.message||e).slice(0,150)}
const arr=[];for(let dx=-2;dx<=2;dx++)for(let dz=-2;dz<=2;dz++){let has=true;try{has=!!rt.invokeVirtual(lvl,'hasChunk','(II)Z',[cx0+dx,cz0+dz])}catch(e){}if(!has)continue;for(let dy=-4;dy<=4;dy++)arr.push(rt.invokeStatic('net/minecraft/core/SectionPos','asLong','(III)J',[cx0+dx,cy0+dy,cz0+dz]))}
out.sections=arr.length;const cache=rt.newInstance('net/minecraft/client/renderer/chunk/RenderRegionCache','()V',[]);
const sort=rt.invokeStatic('com/mojang/blaze3d/vertex/VertexSorting','byDistance','(FFF)Lcom/mojang/blaze3d/vertex/VertexSorting;',[0,0,0]);
for(const node of arr){if(out.fails.length>=2||out.tried>=4000)break;
 let reg=null;try{reg=rt.invokeVirtual(cache,'createRegion','(Lnet/minecraft/client/multiplayer/ClientLevel;J)Lnet/minecraft/client/renderer/chunk/RenderSectionRegion;',[lvl,node])}catch(e){continue}
 if(!reg)continue;out.tried++;
 const sp=rt.invokeStatic('net/minecraft/core/SectionPos','of','(J)Lnet/minecraft/core/SectionPos;',[node]);
 try{const r=rt.invokeVirtual(comp,'compile','(Lnet/minecraft/core/SectionPos;Lnet/minecraft/client/renderer/chunk/RenderSectionRegion;Lcom/mojang/blaze3d/vertex/VertexSorting;Lnet/minecraft/client/renderer/SectionBufferBuilderPack;)Lnet/minecraft/client/renderer/chunk/SectionCompiler$Results;',[sp,reg,sort,pack]);
  out.ok++;try{rt.invokeVirtual(r,'release','()V',[])}catch(e){}}
 catch(e){let j=e;if(e&&typeof e==='object'&&!e.__cls){j=e.javaException||e.__javaException||e.cause||e}
  out.fails.push({sec:S(sp),jsType:e===null?'null':typeof e,jsMsg:String(e&&e.message||e).slice(0,300),chain:(j&&j.__cls)?desc(j):null,stack:String(e&&e.stack||'').slice(0,1200)})}
 try{rt.invokeVirtual(pack,'discardAll','()V',[])}catch(e){}}
}catch(e){out.err=String(e&&(e.stack||e.message)||e).slice(0,900)}
try{console.info('[FRZ2-diag2] '+JSON.stringify(out).slice(0,40000))}catch(e){}return {tried:out.tried,ok:out.ok,fails:out.fails.length,err:out.err}}
