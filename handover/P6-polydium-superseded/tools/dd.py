import zipfile,json,base64
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
for n in ['org/polyfrost/polydium/client/perf/GlPassDirty.class','org/polyfrost/polydium/mixin/client/perf/opengl/MixinGlDrawSetupDedup.class']:
  open('x-'+n.split('/')[-1],'wb').write(z.read(n))
L=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
o=base64.b64encode(z.read('org/polyfrost/polydium/mixin/client/perf/opengl/MixinGlDrawSetupDedup.class')).decode()
for f in ['C6-C-entries.final-0416.json','C6-polydium-relocated.final-0416.json']:
  d=json.load(open(L+'\\ports\\50-c6-final\\'+f))
  for i,e in enumerate(d):
    if e['original']==o: open('x-c6-%s-%d-DrawSetupDedup.class'%(f[:4],i),'wb').write(base64.b64decode(e['ported'])); print(f,i,e['name'])
