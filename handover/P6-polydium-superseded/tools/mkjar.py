import zipfile,base64,json,os
L=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\LO1-leftout-mixins'
P=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P6-polydium-superseded'
src=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar'
c6={}
for f in ['C6-polydium-relocated.final-0416.json','C6-C-entries.final-0416.json']:
  d=json.load(open(L+'\\ports\\50-c6-final\\'+f)); d=d if isinstance(d,list) else [d]
  for e in d: c6[e['original']]=base64.b64decode(e['ported'])
out=P+r'\work\out'
mine={}
for r,_,fs in os.walk(out):
  for f in fs: p=os.path.join(r,f); mine[os.path.relpath(p,out).replace('\\','/')]=open(p,'rb').read()
zi=zipfile.ZipFile(src)
for name,repl in [('fc-before.jar',{}),('fc-after.jar',mine)]:
  zo=zipfile.ZipFile(P+'\\work\\'+name,'w',zipfile.ZIP_DEFLATED)
  for i in zi.infolist():
    b=zi.read(i.filename); b=c6.get(base64.b64encode(b).decode(),b)
    zo.writestr(i.filename, repl.get(i.filename,b))
  zo.close()
print('ok',sorted(mine))
