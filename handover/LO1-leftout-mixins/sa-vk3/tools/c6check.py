import json,zipfile,base64,os
sa=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
jar=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
d=json.load(open(sa+r'\ports\50-c6-final\C6-polydium-relocated.final-0416.json'))
for n in ['MixinVulkanDeferPipelineDestroy','MixinVulkanDescriptorPushSkip']:
  o=jar.read('org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class'%n); k=base64.b64encode(o).decode()
  for i,e in enumerate(d):
    if e['original']==k:
      p=base64.b64decode(e['ported']); open(sa+r'\sa-vk3\work\%s.c6final.class'%n,'wb').write(p)
      old=open(sa+r'\sa-vk1\work\c6\%s.class'%n,'rb').read()
      print(n,'final-0416 index',i,'len',len(o),'ported',len(p),'same as vk1 c6 copy:',p==old)
