import zipfile,re,sys
hits={}
for jar in [r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar']+[j for j in __import__('glob').glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\oneconfig*.jar')]:
    z=zipfile.ZipFile(jar)
    for n in z.namelist():
        if not n.endswith('.class'): continue
        b=z.read(n)
        if b'OneConfigUIScreen' in b and 'OneConfigUIScreen' not in n: hits.setdefault(jar.split('\\')[-1],[]).append(n)
for k,v in hits.items(): print(k,len(v)); [print('  ',x) for x in v[:40]]
