import zipfile,os,base64,json
src=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar'
out=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\polydium-ported.jar'; out6=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\polydium-c6.jar'
port={}
for n in ['MixinVulkanClosedTextureSkip','MixinVulkanDepthBiasEnable','MixinVulkanDescriptorPushSkip','MixinVulkanDescriptorWrite']:
  port['org/polyfrost/polydium/mixin/client/perf/vulkan/%s.class'%n]=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins\sa-vk1\work\out\org\polyfrost\polydium\mixin\client\perf\vulkan\%s.class'%n,'rb').read()
c6={}
for f in ['C6-polydium-relocated.json','C6-C-entries.json']:
  for e in json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\C6-polydium-scoped\ports\\'[:-1]+f)): c6[e['original']]=base64.b64decode(e['ported'])
zi=zipfile.ZipFile(src)
for o,repl in [(out6,{}),(out,port)]:
  zo=zipfile.ZipFile(o,'w',zipfile.ZIP_DEFLATED)
  for i in zi.infolist():
    b=zi.read(i.filename)
    b=c6.get(base64.b64encode(b).decode(),b)
    zo.writestr(i.filename, repl.get(i.filename,b))
  zo.close()
print('ok')
