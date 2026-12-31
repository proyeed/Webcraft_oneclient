()=>{const rt=__minecraftEngineSite.engine.runtime,out={};
// E9 test probe: which JavaScript function GuiRenderer's executeDraw / executeDrawRange copies resolve to, and whether the
// resolved function's source mentions the drawKept handler (i.e. is the Mixin-merged body). Read-only.
const G='net/minecraft/client/gui/render/GuiRenderer';
const ED='executeDraw(Lnet/minecraft/client/gui/render/GuiRenderer$Draw;Lcom/mojang/renderpearl/api/commands/RenderPass;)V';
const W='executeDrawRange$mixinextras$wrapped$100(Ljava/util/function/Supplier;Lcom/mojang/blaze3d/pipeline/RenderTarget;Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;II)V';
for(const k of ['_getCompiledOrNativeMethod','_lookupMethodHierarchy','compileMethod'])out['src.'+k]=typeof rt[k]==='function'?String(rt[k]).slice(0,500):typeof rt[k];
let d=null;try{d=rt._resolveClassNoInit(G)}catch(e){out.err=String(e)}
const look=(k)=>{const r={};
 try{const md=d.methodDefs[k];r.def=!!md;r.code=!!(md&&md.code);r.own=md&&md._own;r.unsplit=!!(md&&md._unsplit);r.source=!!(md&&md._source)}catch(e){r.defErr=String(e).slice(0,100)}
 for(const [nm,args] of [['_getCompiledOrNativeMethod',[d,k]],['_getCompiledOrNativeMethod',[G,k]],['_lookupMethodHierarchy',[d,k]],['_lookupMethodHierarchy',[G,k]]]){
  try{const f=rt[nm](...args);const s=f?String(f.fn||f):'';r[nm+(typeof args[0]==='string'?'(name)':'(def)')]=f?{type:typeof f,len:s.length,drawKept:/drawKept/.test(s),executeDraw:/executeDraw/.test(s),head:s.slice(0,200)}:null}catch(e){r[nm+(typeof args[0]==='string'?'(name)':'(def)')]='ERR '+String(e).slice(0,120)}}
 try{const f=d.methods&&d.methods[k];r.inTable=typeof f}catch(e){}
 return r};
if(d){out.executeDraw=look(ED);out.wrapped=look(W);out.drawKeptHandler=Object.keys(d.methodDefs).filter(k=>/drawKept/.test(k))}
console.log('[E9-fn] '+JSON.stringify(out));return{logged:true}}
