"""findtgt.py STR... : mixin classes in all pack jars (nested too) containing every STR."""
import zipfile, io, os, sys
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
pats = [p.encode() for p in sys.argv[1:]] + [b'Lorg/spongepowered/asm/mixin/Mixin;']
def scan(z, pre):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), pre + n + '!/')
            except Exception: pass
        elif n.endswith('.class') or n.endswith('refmap.json'):
            b = z.read(n)
            if all(p in b for p in pats[:-1]) and (n.endswith('.json') or pats[-1] in b):
                print(pre + n)
for f in sorted(os.listdir(D)):
    if f.endswith('.jar'): scan(zipfile.ZipFile(os.path.join(D, f)), f + '!/')
