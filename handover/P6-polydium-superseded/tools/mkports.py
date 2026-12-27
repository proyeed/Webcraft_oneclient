import zipfile,base64,json,os
P=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P6-polydium-superseded'
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
B='org/polyfrost/polydium/'
E=[
('mixin/client/perf/MixinCuboidItemSharedQuads','Polydium P6: MixinCuboidItemSharedQuads on 26.3 CuboidItemModelWrapper.update: 26.2 wrapped List.addAll (quad copy into prepareQuadList); 26.3 hands the layer ItemQuads via LayerRenderState.setQuads, which polydium$shareQuads now wraps (fresh layer: SharedItemQuads.polydium$shareQuads stores the reference once; else original setQuads)'),
('mixin/client/perf/MixinItemLayerSharedQuads','Polydium P6: MixinItemLayerSharedQuads on 26.3 LayerRenderState: @Shadow quads List -> ItemQuads; polydium$shareQuads(ItemQuads); dropSharedQuads at HEAD clear() (kept); copySharedQuads 26.2 HEAD prepareQuadList -> HEAD setQuads(ItemQuads) (drops the share before the new value is stored)'),
('client/perf/SharedItemQuads','Polydium P6: SharedItemQuads.polydium$shareQuads(List<BakedQuad>) -> (ItemQuads) for the 26.3 LayerRenderState.quads type; used only by MixinCuboidItemSharedQuads/MixinItemLayerSharedQuads'),
('mixin/client/perf/MixinEntityOutlineGate','Polydium P6: MixinEntityOutlineGate on 26.3 LevelRenderer: recordAnyOutline on render() INVOKE PreparedFrame.hasAnyOutline (26.3s one call per frame); clearOnlyWithOutlines 26.2 lambda$addMainPass$0 -> GETFIELD currentFrameRendersEntityOutline in executeOutline(PreparedFrame); blitOnlyWithOutlines 26.2 doEntityOutline -> blitEntityOutline'),
('mixin/client/perf/MixinScissorRenderAreaY','Polydium P6: MixinScissorRenderAreaY 26.2 RenderPass (class) -> 26.3 FrontendRenderPass.enableScissor: offsetByAreaY on RenderArea.height() supplies the y bound renderArea.y()+height; the 2nd RenderArea.y() read of 26.3s own bound is wrapped to 0 so y is added once'),
('mixin/client/perf/opengl/MixinGlBlendEnableIndexed','Polydium P6: MixinGlBlendEnableIndexed on 26.3 GlStateManager: 26.2 WrapOperation on BooleanState.enable/disable in _enableBlend/_disableBlend -> HEAD @Inject of _enableBlend(I)/_disableBlend(I) driving 26.3s per-index BLEND_ENABLE cache (Iris pack -> global; stale epoch -> flip BLEND_ENABLE[index] so 26.3 re-issues glEnablei/glDisablei once); supersedes C6-polydium-relocated.final-0416.json#32'),
('mixin/client/perf/opengl/MixinGlRenderPassDirty','Polydium P6: MixinGlRenderPassDirty on 26.3 GlRenderPass: @Shadow dirtyUniforms Set -> BooleanList, uniforms HashMap shadow dropped; invalidateBindings 26.2 RETURN drawMultipleIndexed (moved to FrontendRenderPass, per-draw uniforms via setUniform(int,Object)) -> WrapOperation on dirtyUniforms.set(index,true) in setUniform(ILjava/lang/Object;)V; markDrawing kept on the 26.3 draw methods; supersedes C6-polydium-relocated.final-0416.json#38'),
('client/perf/GlPassDirty','Polydium P6: GlPassDirty.drawing Set<?> -> BooleanList (26.3 GlRenderPass.dirtyUniforms type) for MixinGlRenderPassDirty.markDrawing'),
]
os.makedirs(P+r'\ports',exist_ok=True)
for path,name in E:
  o=z.read(B+path+'.class'); p=open(P+'\\work\\out\\'+(B+path).replace('/','\\')+'.class','rb').read()
  fn=P+r'\ports\P6-'+path.split('/')[-1]+'.json'
  json.dump({'name':name,'original':base64.b64encode(o).decode(),'ported':base64.b64encode(p).decode(),'length':len(o)},open(fn,'w'))
  print(fn.split('\\')[-1],len(o),len(p))
