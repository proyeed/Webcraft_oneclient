import zipfile,base64,json
sa=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
names={
'MixinVulkanDeferPipelineDestroy':'Polydium: MixinVulkanDeferPipelineDestroy on 26.3 VulkanDevice: 26.2 pipelineCache/clearPipelineCache() gone; polydium$deferPipelineDestroy wraps 26.3 compilePipeline -> VulkanRenderPipeline.compile and records each pipeline, clearPipelineCache() is now Polydium code that sends every still-open one through 26.3 VulkanRenderPipeline.close() (= commandEncoder.queueForDestroy, once via the closed flag) before close() runs commandEncoder.destroy(); supersedes C6-polydium-relocated.final-0416.json#60',
'MixinVulkanDescriptorPushSkip':'Polydium: MixinVulkanDescriptorPushSkip on 26.3 VulkanRenderPass: slot mirror kept per 26.3 binding index; mirrorSlot wraps ReferenceList.set in setUniform(int,Object), clearSlot wraps ReferenceList.clear in setPipeline (26.2: HashMap.put/remove in setUniform(String,..)/bindTexture); skip check reads the mirror via VulkanDynamicState.changesDescriptors(long,long,ReferenceList); replaces sa-vk1 vk1-MixinVulkanDescriptorPushSkip.json; supersedes C6-polydium-relocated.final-0416.json#63',
}
for n,nm in names.items():
  o=z.read('org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class'%n)
  p=open(sa+r'\sa-vk3\work\out\org\polyfrost\polydium\mixin\client\perf\vulkan\%s.class'%n,'rb').read()
  json.dump({'name':nm,'original':base64.b64encode(o).decode(),'ported':base64.b64encode(p).decode(),'length':len(o)},open(sa+r'\sa-vk3\ports\vk3-%s.json'%n,'w'))
  if n=='MixinVulkanDescriptorPushSkip':
    v1=json.load(open(sa+r'\sa-vk1\ports\vk1-MixinVulkanDescriptorPushSkip.json'))
    print('same original as vk1:',v1['original']==base64.b64encode(o).decode())
  print(n,len(o),len(p))
