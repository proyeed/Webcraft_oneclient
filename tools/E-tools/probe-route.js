()=>{const rt=__minecraftEngineSite.engine.runtime,out={};
// E9 TEST ONLY (diagnosis, in the running page, never handed over): route the port's 6-argument
// GuiRenderer.executeDrawRange(..., boolean clearDepth) to Mojang's path as Mixin changed it: clear depth like Mojang's draw()
// does when the flag is set, then the 5-argument executeDrawRange (PolyCompose's @WrapMethod -> original copy -> merged
// executeDraw with drawKept). Shows whether that call path makes the kept-mesh card draw.
const G='net/minecraft/client/gui/render/GuiRenderer',P='Ljava/util/function/Supplier;Lcom/mojang/blaze3d/pipeline/RenderTarget;Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;II';
try{const d=rt._resolveClassNoInit(G);
 const f5=rt._getCompiledOrNativeMethod(d,'executeDrawRange','('+P+')V');out.f5=f5?{type:typeof f5.fn,owner:f5.owner&&f5.owner.name}:null;
 const k6='executeDrawRange('+P+'Z)V';out.had6=typeof(d.methods&&d.methods[k6]);
 if(f5&&typeof f5.fn==='function'&&!self.__e9route){self.__e9route={calls:0,err:null};const R=self.__e9route;
  const fn=function(r,...a){R.calls++;try{const self_=a[0],tgt=a[2],z=a[6];
   if(z){const dev=rt.invokeStatic('com/mojang/blaze3d/systems/RenderSystem','getDevice','()Lcom/mojang/renderpearl/api/device/GpuDevice;',[]),
     enc=rt.invokeInterface(dev,'com/mojang/renderpearl/api/device/GpuDevice','createCommandEncoder','()Lcom/mojang/renderpearl/api/commands/CommandEncoder;',[]),
     dt=rt.invokeVirtual(tgt,'getDepthTexture','()Lcom/mojang/renderpearl/api/textures/GpuTexture;',[]);
    dt&&rt.invokeInterface(enc,'com/mojang/renderpearl/api/commands/CommandEncoder','clearDepthTexture','(Lcom/mojang/renderpearl/api/textures/GpuTexture;D)V',[dt,1])}
   return f5.fn(r,self_,a[1],a[2],a[3],a[4],a[5])}catch(e){R.err=R.err||String(e&&(e.stack||e)).slice(0,400);throw e}};
  fn.__isCompiled=true;d.methods[k6]=fn;d.methodDefs&&d.methodDefs[k6]&&(d.methodDefs[k6].__e9=1);rt._invalidateCaches&&rt._invalidateCaches(!1);out.installed=true}
}catch(e){out.err=String(e&&(e.stack||e)).slice(0,500)}
out.route=self.__e9route||null;console.log('[E9-route] '+JSON.stringify(out));return out}
