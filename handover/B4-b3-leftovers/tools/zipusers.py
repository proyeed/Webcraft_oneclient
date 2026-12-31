"""List every java/util/zip/ZipFile and ZipEntry method that Webcraft's engine classes and the 140 mod jars call.
Usage: python zipusers.py"""
import os, re, io, zipfile, collections
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'

def refs(b):
    # constant pool walk: collect Methodref/InterfaceMethodref owner.name:desc for zip classes
    out = set()
    try:
        cp_count = int.from_bytes(b[8:10], 'big'); i = 10; cp = [None] * cp_count; k = 1
        while k < cp_count:
            t = b[i]
            if t == 1:
                l = int.from_bytes(b[i + 1:i + 3], 'big'); cp[k] = ('u', b[i + 3:i + 3 + l].decode('utf-8', 'replace')); i += 3 + l
            elif t in (3, 4): i += 5
            elif t in (5, 6): i += 9; k += 1
            elif t == 7 or t == 8 or t == 16 or t == 19 or t == 20: cp[k] = (t, int.from_bytes(b[i + 1:i + 3], 'big')); i += 3
            elif t in (9, 10, 11, 12, 17, 18): cp[k] = (t, int.from_bytes(b[i + 1:i + 3], 'big'), int.from_bytes(b[i + 3:i + 5], 'big')); i += 5
            elif t == 15: i += 4
            else: return out
            k += 1
        for e in cp:
            if e and e[0] in (10, 11):
                owner = cp[cp[e[1]][1]][1]; nt = cp[e[2]]; name = cp[nt[1]][1]; desc = cp[nt[2]][1]
                if owner in ('java/util/zip/ZipFile', 'java/util/jar/JarFile'): out.add(owner + '.' + name + desc)
    except Exception:
        pass
    return out

who = collections.defaultdict(set)
for d, _, fs in os.walk(E):
    for f in fs:
        if f.endswith('.class'):
            for r in refs(open(os.path.join(d, f), 'rb').read()): who[r].add('engine:' + os.path.join(d, f)[len(E) + 1:])

def walk(z, tag):
    for n in z.namelist():
        if n.endswith('.class'):
            for r in refs(z.read(n)): who[r].add(tag + ':' + n)
        elif n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), tag + '!' + n.rsplit('/', 1)[-1])
            except Exception: pass
for j in sorted(os.listdir(MODS)):
    if j.endswith('.jar'): walk(zipfile.ZipFile(os.path.join(MODS, j)), j)
for k in sorted(who):
    users = sorted(who[k])
    print(k, len(users), users[:4])
