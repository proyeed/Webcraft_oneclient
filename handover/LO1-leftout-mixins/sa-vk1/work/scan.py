import zipfile,json,base64,re
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
h=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C6-polydium-scoped\ports'
ent={}
for f in ['C6-polydium-relocated.json','C6-C-entries.json','C6-D-entries-scoped.json']:
  for i,e in enumerate(json.load(open(h+'\\'+f))): ent.setdefault(e['original'],[]).append(f+'#'+str(i))
for n in z.namelist():
  if not n.endswith('.class'): continue
  b=z.read(n)
  if any(k in b for k in [b'VulkanBindGroupLayout',b'TextureViewAndSampler',b'LayoutSlots',b'VulkanTextureBindingAccessor',b'VulkanDescriptorWrites',b'VulkanDynamicState',b'polydium$pushDescriptors']):
    print(n, len(b), ent.get(base64.b64encode(b).decode(),'-'))
print(json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\..\..\..\..\..\..\..\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\gpu-relocations.json'.replace(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\..\..\..\..\..\..\..','C:')) ) if False else '')
