import zipfile,json,base64,os,glob
L=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
P=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P6-polydium-superseded'
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar')
want=['MixinCuboidItemSharedQuads','MixinEntityOutlineGate','MixinItemLayerSharedQuads','MixinScissorRenderAreaY','MixinGlBlendEnableIndexed','MixinGlRenderPassDirty']
found={}
for n in z.namelist():
  b=n.rsplit('/',1)[-1][:-6] if n.endswith('.class') else None
  if b in want: found[b]=n
  if n.endswith('.json') and 'mixin' in n.lower(): print('cfg',n)
print(found)
# all port entries anywhere in build input dirs with these originals
orig={base64.b64encode(z.read(v)).decode():k for k,v in found.items()}
dirs=glob.glob(L+r'\ports\*\*.json')+glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\p1\ports\*\*.json')+glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P90-4-b90-start\ports\P90-4\*.json')
for f in dirs:
  try: d=json.load(open(f,encoding='utf-8'))
  except Exception as e: print('bad',f,e); continue
  d=d if isinstance(d,list) else [d]
  for i,e in enumerate(d):
    if isinstance(e,dict) and e.get('original') in orig: print('ENTRY',orig[e['original']],f,i,e.get('name','')[:200])
for k,v in found.items():
  out=P+'\\work\\orig\\'+v.replace('/','\\'); os.makedirs(os.path.dirname(out),exist_ok=True); open(out,'wb').write(z.read(v))
