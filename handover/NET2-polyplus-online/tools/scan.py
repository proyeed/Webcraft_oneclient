import zipfile,sys,re,os
j=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar'
out=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET2-polyplus-online\cls'
z=zipfile.ZipFile(j)
pats=[b'were not accepted',b'tos.json',b'privacy.json',b'websocket',b'Terms of Service',b'plus.polyfrost.org',b'data-v2']
hits={}
for n in z.namelist():
    if not n.endswith('.class') or '/libs/' in n: continue
    d=z.read(n)
    for p in pats:
        if p in d: hits.setdefault(p,[]).append(n)
    if any(p in d for p in pats):
        fp=os.path.join(out,n); os.makedirs(os.path.dirname(fp),exist_ok=True); open(fp,'wb').write(d)
for p,v in hits.items():
    print('==',p,len(v));
    for x in v[:40]: print('  ',x)
# nested jars
print([n for n in z.namelist() if n.endswith('.jar')][:30])
