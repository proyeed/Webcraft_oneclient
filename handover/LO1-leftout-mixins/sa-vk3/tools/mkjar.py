import zipfile,base64,json
sa=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
src=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar'
P='org/polyfrost/polydium/mixin/client/perf/vulkan/'
names=['MixinVulkanDeferPipelineDestroy','MixinVulkanDescriptorPushSkip']
c6={}
for f in ['C6-polydium-relocated.final-0416.json','C6-C-entries.final-0416.json']:
  d=json.load(open(sa+'\\ports\\50-c6-final\\'+f)); d=d if isinstance(d,list) else [d]
  for e in d: c6[e['original']]=base64.b64decode(e['ported'])
port={P+n+'.class':open(sa+'\\sa-vk3\\work\\out\\'+P.replace('/','\\')+n+'.class','rb').read() for n in names}
zi=zipfile.ZipFile(src)
for out,repl in [(sa+r'\sa-vk3\work\fc-c6.jar',{}),(sa+r'\sa-vk3\work\fc-ported.jar',port)]:
  zo=zipfile.ZipFile(out,'w',zipfile.ZIP_DEFLATED)
  for i in zi.infolist():
    if not (i.filename.startswith(P) or i.filename.endswith('.json')): continue
    b=zi.read(i.filename); b=c6.get(base64.b64encode(b).decode(),b)
    zo.writestr(i.filename, repl.get(i.filename,b))
  zo.close()
print('ok')
