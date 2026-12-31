"""MIX2: Polydium jars for FitCheck. fc-before = jar + every shipped port (first entry per original wins, build order);
fc-after = fc-before with the MIX2 classes from work\out."""
import zipfile,base64,json,os,glob
H=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
W=H+r'\MIX2-polydium-oneconfig\work'
src=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polydium-1.4.25+26.2.jar'
dirs=sorted(d for d in glob.glob(H+r'\B93-3\ports\*') if os.path.isdir(d))+sorted(d for d in glob.glob(H+r'\B90-beta90\p1\ports\*') if os.path.isdir(d))+[H+r'\P1-pruned-injectors\ports',H+r'\NET1-polyplus-connection\ports',H+r'\P90-4-b90-start\ports\P90-4']
ported={}
for d in dirs:
  for f in sorted(glob.glob(d+r'\*.json')):
    x=json.load(open(f)); x=x if isinstance(x,list) else [x]
    for e in x: ported.setdefault(e['original'],base64.b64decode(e['ported']))
out=W+r'\out'; mine={}
for r,_,fs in os.walk(out):
  for f in fs: p=os.path.join(r,f); mine[os.path.relpath(p,out).replace('\\','/')]=open(p,'rb').read()
zi=zipfile.ZipFile(src)
for name,repl in [('fc-before.jar',{}),('fc-after.jar',mine)]:
  zo=zipfile.ZipFile(W+'\\'+name,'w',zipfile.ZIP_DEFLATED)
  for i in zi.infolist():
    b=zi.read(i.filename); b=ported.get(base64.b64encode(b).decode(),b)
    zo.writestr(i.filename, repl.get(i.filename,b))
  zo.close()
print('ok',sorted(mine))
