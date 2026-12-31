"""List every org/lwjgl/stb method ref used by the 140 jars (incl. nested jars) that the STB stand-in jar does not define."""
import zipfile, struct, io, glob, subprocess, sys
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
def cpool(b):
    n = struct.unpack('>H', b[8:10])[0]; cp = [None] * n; p = 10; i = 1
    while i < n:
        t = b[p]
        if t == 1:
            l = struct.unpack('>H', b[p+1:p+3])[0]; cp[i] = ('u', b[p+3:p+3+l].decode('utf-8', 'replace')); p += 3 + l
        elif t in (3, 4): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t in (7, 8, 16, 19): cp[i] = (t, struct.unpack('>H', b[p+1:p+3])[0]); p += 3
        elif t == 20: p += 3
        elif t == 15: p += 4
        elif t in (9, 10, 11, 12, 17, 18): cp[i] = (t, struct.unpack('>HH', b[p+1:p+5])); p += 5
        else: p += 5
        i += 1
    return cp
def refs(b):
    cp = cpool(b); out = set()
    for e in cp:
        if e and e[0] in (10, 11):
            ci, nti = e[1]; cls = cp[cp[ci][1]][1]
            if cls.startswith('org/lwjgl/stb/'):
                nm, ds = cp[nti][1]; out.add(cls + '.' + cp[nm][1] + cp[ds][1])
    return out
def walk(z, name, acc):
    for n in z.namelist():
        if n.endswith('.class'):
            try:
                for r in refs(z.read(n)): acc.setdefault(r, set()).add(name)
            except Exception: pass
        elif n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), name, acc)
            except Exception: pass
acc = {}
for j in glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar'):
    walk(zipfile.ZipFile(j), j.rsplit('\\', 1)[1], acc)
have = set()
sz = zipfile.ZipFile(ET + r'\standin-stb\webcraft-stb-standin.jar')
for n in sz.namelist():
    if n.endswith('.class'):
        o = subprocess.run([sys.executable, ET + r'\methods.py', sz.filename, n], capture_output=True, text=True).stdout.split()
        for i in range(1, len(o), 2): have.add(n[:-6] + '.' + o[i])
for r in sorted(acc):
    print('MISSING' if r not in have else 'ok     ', r, sorted(acc[r])[:4])
