import zipfile,base64,json
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
names={
'MixinVulkanClosedTextureSkip':'Polydium: MixinVulkanClosedTextureSkip on 26.3 VulkanRenderPass: closed-texture check reads the slot-indexed ReferenceList<Object> uniforms + VulkanRenderPipeline.uniforms() (COMBINED_IMAGE_SAMPLER, TextureViewAndSampler.view()) instead of 26.2 HashMap textures + VulkanBindGroupLayout.entries() (SAMPLED_IMAGE); renderpearl names; supersedes C6-polydium-relocated.json#58',
'MixinVulkanDepthBiasEnable':'Polydium: MixinVulkanDepthBiasEnable on 26.3 VulkanRenderPipeline.compile(VulkanDevice,BackendRenderPipeline\): @Local argsOnly CreateInfo and CreateInfo.depthStencilState() instead of 26.2 RenderPipeline.getDepthStencilState(); supersedes C6-polydium-relocated.json#62',
'MixinVulkanDescriptorPushSkip':'Polydium: MixinVulkanDescriptorPushSkip on 26.3 VulkanRenderPass: redundant-push check compares the slot-indexed ReferenceList<Object> uniforms through the jar\'s VulkanDynamicState.changesDescriptors(long,long,ReferenceList); 26.2 HashMap mirroring injectors (mirrorSlot/clearSlot on HashMap.put/remove in setUniform(String,..)/bindTexture) replaced because 26.3 setUniform(int,Object) stores by slot itself; supersedes C6-polydium-relocated.json#63',
'MixinVulkanDescriptorWrite':'Polydium: MixinVulkanDescriptorWrite on 26.3 VulkanRenderPass: raw descriptor write loop over VulkanRenderPipeline.uniforms() and slot-indexed ReferenceList<Object> uniforms (UNIFORM_BUFFER/COMBINED_IMAGE_SAMPLER/TEXEL_BUFFER, gpuFormat()); 26.2 VulkanRenderPass.VALIDATION (=SharedConstants.IS_RUNNING_IN_IDE) read at its source; supersedes C6-polydium-relocated.json#64',
}
for n,nm in names.items():
  o=z.read('org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class'%n)
  p=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\out\org\polyfrost\polydium\mixin\client\perf\vulkan\%s.class'%n,'rb').read()
  json.dump({'name':nm,'original':base64.b64encode(o).decode(),'ported':base64.b64encode(p).decode(),'length':len(o)},open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\ports\vk1-%s.json'%n,'w'))
  print(n,len(o),len(p))
