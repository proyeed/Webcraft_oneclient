import zipfile,json,base64,glob
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
for n in z.namelist():
  if n.endswith('.class') and b'GlPassDirty' in z.read(n): print('jar',n)
L=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
for f in glob.glob(L+r'\ports\*\*.json'):
  d=json.load(open(f,encoding='utf-8')); d=d if isinstance(d,list) else [d]
  for i,e in enumerate(d):
    if isinstance(e,dict) and 'ported' in e and b'GlPassDirty' in base64.b64decode(e['ported']): print('port',f.split('\\')[-1],i,e['name'][:120])
