()=>{const out={};const rt=__minecraftEngineSite.engine.runtime;
// E7 test probe: PolyCompose's backdrop uniform slots (the buffers whose rewrites hit "bufferSubData: no buffer"):
// buffer class, GL handle, usage, closed, and whether Polydium's GlSubData port takes the write.
const step=(k,f)=>{try{out[k]=f()}catch(e){out[k]='ERR '+String(e&&(e.message||e)).slice(0,300)}};
const list=l=>{const r=[];if(!l)return r;const it=rt.invokeInterface(l,'java/util/Collection','iterator','()Ljava/util/Iterator;',[]);
 while(rt.invokeInterface(it,'java/util/Iterator','hasNext','()Z',[]))r.push(rt.invokeInterface(it,'java/util/Iterator','next','()Ljava/lang/Object;',[]));return r};
const B='org/polyfrost/compose/minecraft/render/blaze/';
let slots=null;
step('slots',()=>{slots=rt.getStatic(B+'BlazeBackdrop','slots','L'+B+'UniformSlots;');return slots?slots.__cls:null});
step('buffers',()=>list(rt.getField(slots,B+'UniformSlots','buffers','Ljava/util/ArrayList;')).slice(0,6).map(b=>{const e={cls:b&&b.__cls};
 try{e.closed=rt.invokeVirtual(b,'isClosed','()Z',[])}catch(x){e.closed='ERR '+String(x).slice(0,80)}
 try{e.usage=rt.invokeVirtual(b,'usage','()I',[])}catch(x){e.usage='ERR '+String(x).slice(0,80)}
 try{e.size=String(rt.invokeVirtual(b,'size','()J',[]))}catch(x){e.size='ERR '+String(x).slice(0,80)}
 try{e.handle=rt.invokeVirtual(b,'handle','()I',[])}catch(x){e.handle='ERR '+String(x).slice(0,80)}
 try{e.subData=rt.invokeStatic('org/polyfrost/polydium/client/perf/GlSubData','applies','(Lcom/mojang/renderpearl/api/buffers/GpuBuffer;)Z',[b])}catch(x){e.subData='ERR '+String(x).slice(0,120)}
 try{e.dsa=!!rt.invokeInterface(b,'org/polyfrost/polydium/mixin/client/perf/GlBufferDirectAccessor','polydium$dsa','()Lcom/mojang/renderpearl/backend/opengl/DirectStateAccess;',[])}catch(x){e.dsa='ERR '+String(x).slice(0,120)}
 return e}));
step('next',()=>rt.getField(slots,B+'UniformSlots','next','I'));
console.log('[E7-slots] '+JSON.stringify(out));return out}
