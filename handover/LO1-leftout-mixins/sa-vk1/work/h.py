import zipfile,json,base64
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
for n in ['client/perf/VulkanDynamicState','client/perf/VulkanDynamicState$Bindings','client/perf/VulkanDynamicState$LayoutSlots','client/perf/VulkanLegacyRendering$Device','mixin/client/perf/vulkan/MixinVulkanBindGroupLayoutSlots','mixin/client/perf/vulkan/VulkanTextureBindingAccessor','client/perf/VulkanDescriptorWrites']:
  open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\h\\'[:-1]+n.split('/')[-1]+'.class','wb').write(z.read('org/polyfrost/polydium/'+n+'.class'))
d=json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C6-polydium-scoped\ports\C6-polydium-relocated.json'))
open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\h\VulkanDescriptorWrites.c6.class','wb').write(base64.b64decode(d[8]['ported']))
