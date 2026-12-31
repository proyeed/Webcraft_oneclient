"""Check that every class in ports\\classes replaces a class that exists in a mod jar (a source port may not add classes).
Usage: python injar.py"""
import zipfile, io, os
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers\ports\classes')
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
names = set()
def walk(z):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))))
        elif n.endswith('.class'): names.add(n)
for j in MODS.glob('*.jar'):
    if any(j.name.startswith(p) for p in ('zmatcomp', 'zfastsurface', 'zfastnoise', 'c2me', 'modernfix')): walk(zipfile.ZipFile(j))
bad = 0
for p in sorted(H.rglob('*.class')):
    rel = p.relative_to(H).as_posix()
    ok = rel in names
    bad += not ok
    print('ok ' if ok else 'NEW', rel)
print('new classes:', bad)
