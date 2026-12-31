((V,q)=>{try{if(!q||q.__e096)return;q.__e096=1;
// E9 recipe 096: Webcraft's port of 26.3 GuiRenderer draws through its own executeDrawRange(Supplier,RenderTarget,
// GpuBufferSlice,int,int,boolean clearDepth), which inlines the per-Draw work. Mojang's executeDrawRange(...,int,int) and
// executeDraw(Draw,RenderPass) stay in the class as originals that nothing calls. When mixins change those two (PolyCompose's
// splitForGlass @WrapMethod and the kept-mesh drawKept HEAD, cancellable), the port's path skips them and kept meshes,
// which emit no vertices of their own once captured, are never drawn (OneClient card blank). So, only when a mixin changed
// one of them, the port's 6-argument method goes through Mojang's path as Mixin changed it: clear the target's depth to 0.0
// when the flag is set (what the port does with OptionalDouble.of(0.0) when opening its pass), then Mojang's
// executeDrawRange, which runs the wrap and, per Draw, the merged executeDraw. With no such mixin the port's own method runs.
const G="net/minecraft/client/gui/render/GuiRenderer",P="Ljava/util/function/Supplier;Lcom/mojang/blaze3d/pipeline/RenderTarget;Lcom/mojang/renderpearl/api/buffers/GpuBufferSlice;II",
K5="executeDrawRange("+P+")V",K6="executeDrawRange("+P+"Z)V",KD="executeDraw(Lnet/minecraft/client/gui/render/GuiRenderer$Draw;Lcom/mojang/renderpearl/api/commands/RenderPass;)V";
const changed=()=>{const M=q._engine&&q._engine.mixins;if(!M)return!1;const s=x=>{try{return JSON.stringify(x)||""}catch(e){return""}},all=s(M.whole)+s(M.bytecodeOnly)+s(M.unhooked)+s(M.dormant);
return all.indexOf(G+"."+K5)>=0||all.indexOf(G+"."+KD)>=0};
let fn=null,k=0,said=0;const iv=setInterval(()=>{try{if(++k>600){clearInterval(iv);return}if(!changed())return;
const d=q._resolveClassNoInit(G);if(!d||!d.methods||typeof d.methods[K6]!=="function")return;if(d.methods[K6]===fn)return;
const f5=q._getCompiledOrNativeMethod(d,"executeDrawRange","("+P+")V");if(!f5||typeof f5.fn!=="function")return;
fn=function(r,self,sup,tgt,slice,from,to,clear){if(clear){const dt=r.invokeVirtual(tgt,"getDepthTexture","()Lcom/mojang/renderpearl/api/textures/GpuTexture;",[]);
if(dt){const dev=r.invokeStatic("com/mojang/blaze3d/systems/RenderSystem","getDevice","()Lcom/mojang/renderpearl/api/device/GpuDevice;",[]),
enc=r.invokeInterface(dev,"com/mojang/renderpearl/api/device/GpuDevice","createCommandEncoder","()Lcom/mojang/renderpearl/api/commands/CommandEncoder;",[]);
r.invokeInterface(enc,"com/mojang/renderpearl/api/commands/CommandEncoder","clearDepthTexture","(Lcom/mojang/renderpearl/api/textures/GpuTexture;D)V",[dt,0])}}
return f5.fn(r,self,sup,tgt,slice,from,to)};fn.__isCompiled=!0;d.methods[K6]=fn;q._invalidateCaches&&q._invalidateCaches(!1);
said++||"undefined"!=typeof console&&console.info&&console.info("[E-096] GuiRenderer.executeDrawRange(...,boolean) of the port goes through the mixin-changed executeDrawRange/executeDraw")}
catch(x){"undefined"!=typeof console&&console.warn&&console.warn("[E-096] "+x);clearInterval(iv)}},1e3)}catch(__x){console.warn("[E-096] install failed: "+__x)}})(V,ee)
