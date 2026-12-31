"""MIX2 port entries (LO1/P6 format {name, original, ported, length}); original = bytes in polydium-1.4.25+26.2.jar."""
import zipfile,base64,json,os
M=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\MIX2-polydium-oneconfig'
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
B='org/polyfrost/polydium/'
E=[
('mixin/client/perf/MixinSkipFirstMainClear','Polydium MIX2: MixinSkipFirstMainClear on 26.3 GameRenderer.render()V: 26.2 render(DeltaTracker,Z) took @Local(argsOnly) boolean advanceGameTime; 26.3 extract(DeltaTracker,Z) stores isGameLoadFinished && advanceGameTime && level != null into GameRenderState.shouldRenderLevel, which render() uses to call renderLevel(); handler wraps the renderpearl CommandEncoder.clearColorAndDepthTextures and skips it when shouldRenderLevel && !MainClearCompat.worldClearReplaced() (LevelRenderer lambda$render$0 clears the main target itself)'),
('mixin/client/perf/vulkan/MixinVulkanDeferral','Polydium MIX2: MixinVulkanDeferral on 26.3 VulkanCommandEncoder: @Shadow checkpointStorage type com/mojang/blaze3d/vulkan/checkpoints -> renderpearl/backend/vulkan/checkpoints/CheckpointExtension$CheckpointStorage, RenderPassBackend -> renderpearl/backend/api, plus the gpu-relocations API names in every descriptor and injector target string; all 20 injectors and 9 shadows match beta.93; supersedes C6-polydium-relocated.final-0416.json #61'),
('client/perf/VulkanDeferral','Polydium MIX2: VulkanDeferral on beta.93: replaced() built a RenderPassDescriptor with 26.2 RenderPassDescriptor.create(label) + 3 field writes; 26.3 RenderPassDescriptor is a record -> new RenderPassDescriptor(label, colorAttachments, depthAttachment, renderArea); checkpoint/backend names as MixinVulkanDeferral; supersedes C6 #7'),
('client/perf/VulkanDeferral$Host','Polydium MIX2: VulkanDeferral$Host polydium$checkpointStorage() returns the 26.3 renderpearl/backend/vulkan/checkpoints/CheckpointExtension$CheckpointStorage; supersedes C6 #6'),
('mixin/client/perf/vulkan/MixinVulkanLegacyDevice','Polydium MIX2: MixinVulkanLegacyDevice on 26.3 VulkanDevice: 26.2 ctor had a Set<String> enabled-extensions argument (@Local argsOnly); 26.3 ctor (VulkanInstance, VulkanPhysicalDevice, FeatureSet, VkDevice, long, CheckpointExtension) keeps them in FeatureSet enabledFeatures.extensions(); detectExtensions(CallbackInfo) at TAIL <init> reads @Shadow enabledFeatures and runs Polydium s unchanged VK_KHR_dynamic_rendering / push_descriptor / synchronization2 detection; destroyRenderPasses unchanged at vmaDestroyAllocator in close(); supersedes C6 #75'),
('mixin/client/perf/vulkan/MixinVulkanLegacyPipeline','Polydium MIX2: MixinVulkanLegacyPipeline on 26.3 VulkanRenderPipeline: 26.2 @Shadow layout() -> VulkanBindGroupLayout.handle(); beta.93 has no VulkanBindGroupLayout and keeps the handle in private final long descriptorSetLayout -> @Shadow @Final descriptorSetLayout; useRenderPass unchanged on both VK12.vkCreateGraphicsPipelines calls in compile (require=2); supersedes C6 #78'),
]
os.makedirs(M+r'\ports',exist_ok=True)
for path,name in E:
  o=z.read(B+path+'.class'); p=open(M+'\\work\\out\\'+(B+path).replace('/','\\')+'.class','rb').read()
  fn=M+r'\ports\MIX2-'+path.split('/')[-1].replace('$','_')+'.json'
  json.dump({'name':name,'original':base64.b64encode(o).decode(),'ported':base64.b64encode(p).decode(),'length':len(o)},open(fn,'w'))
  print(os.path.basename(fn),len(o),len(p))
