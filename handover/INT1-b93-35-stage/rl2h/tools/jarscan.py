import zipfile, io, sys, os, re
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
pats = [p.encode() for p in sys.argv[1:]]
def scan(z, name, depth=0):
    for e in z.infolist():
        n = e.filename
        if n.endswith('.jar') and depth < 2:
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), name + '!' + n, depth + 1)
            except Exception: pass
        elif n.endswith('.class'):
            b = z.read(n)
            hits = [p.decode() for p in pats if p in b]
            if hits: print(name, n, hits)
for f in sorted(os.listdir(D)):
    if f.endswith('.jar'): scan(zipfile.ZipFile(os.path.join(D, f)), f)
