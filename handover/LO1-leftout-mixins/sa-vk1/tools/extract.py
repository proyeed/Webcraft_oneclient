import json,zipfile,base64,hashlib,os
h=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; sa=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1'
jar=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
names=['MixinVulkanClosedTextureSkip','MixinVulkanDeferPipelineDestroy','MixinVulkanDepthBiasEnable','MixinVulkanDescriptorPushSkip','MixinVulkanDescriptorWrite']
ent={}
for f in ['C6-polydium-relocated.json','C6-C-entries.json','C6-D-entries-scoped.json']:
  d=json.load(open(os.path.join(h,'C6-polydium-scoped','ports',f)))
  if isinstance(d,dict): d=[d]
  for i,e in enumerate(d): ent.setdefault(e['original'],[]).append((f,i,e['name']))
os.makedirs(sa+r'\work\orig',exist_ok=True);os.makedirs(sa+r'\work\c6',exist_ok=True)
for n in names:
  p='org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class'%n
  b=jar.read(p); k=base64.b64encode(b).decode()
  open(sa+r'\work\orig\%s.class'%n,'wb').write(b)
  hits=ent.get(k,[])
  print(n,len(b),hits)
  for f,i,nm in hits:
    d=json.load(open(os.path.join(h,'C6-polydium-scoped','ports',f))); e=d[i]
    open(sa+r'\work\c6\%s.class'%n,'wb').write(base64.b64decode(e['ported']))
