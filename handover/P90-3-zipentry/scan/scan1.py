import zipfile, os, sys, io, re
D=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
pats=[b'java/util/zip/ZipFile', b'java/util/jar/JarFile', b'java/util/zip/ZipEntry']
hits={}
def scan(z, jarname, depth=0):
    for n in z.namelist():
        if n.endswith('.jar') and depth<2:
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), jarname+'!'+n, depth+1)
            except Exception as e: pass
        elif n.endswith('.class'):
            b=z.read(n)
            if any(p in b for p in pats):
                hits.setdefault(jarname,[]).append(n)
for f in sorted(os.listdir(D)):
    if f.endswith('.jar'):
        scan(zipfile.ZipFile(os.path.join(D,f)), f)
for k,v in hits.items(): print(k, len(v))
import json; json.dump(hits, open(sys.argv[1],'w'), indent=1)
