"""Scan every class in the 140 mod jars (and nested jars) for constant-pool references to a member name, e.g.
KeyEvent.scancode. Prints jar, class, and the matching Methodref/Fieldref. Usage: scanjars.py <owner> <name> [desc]"""
import sys, zipfile, io, struct
from pathlib import Path
M = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
owner, name = sys.argv[1], sys.argv[2]; desc = sys.argv[3] if len(sys.argv) > 3 else None

def refs(b):
    n = struct.unpack('>H', b[8:10])[0]; i = 10; k = 1; cp = [None] * n
    while k < n:
        t = b[i]
        if t == 1: l = struct.unpack('>H', b[i+1:i+3])[0]; cp[k] = ('u', b[i+3:i+3+l].decode('utf-8', 'replace')); i += 3 + l
        elif t in (3, 4): i += 5
        elif t in (5, 6): i += 9; k += 1
        elif t in (7, 8, 16, 19, 20): cp[k] = (t, struct.unpack('>H', b[i+1:i+3])[0]); i += 3
        elif t in (9, 10, 11, 12, 17, 18): cp[k] = (t, struct.unpack('>HH', b[i+1:i+5])); i += 5
        elif t == 15: i += 4
        else: raise ValueError(t)
        k += 1
    u = lambda j: cp[j][1] if cp[j] and cp[j][0] == 'u' else None
    out = []
    for e in cp:
        if e and e[0] in (9, 10, 11):
            ci, nt = e[1]; cn = u(cp[ci][1]); nn, dd = u(cp[nt][1][0]), u(cp[nt][1][1])
            if cn == owner and nn == name and (desc is None or dd == desc): out.append(f'{cn}.{nn}{dd}')
    for e in cp:   # mixin @At target strings
        if e and e[0] == 'u' and f'L{owner};{name}' in e[1]: out.append('string ' + e[1][:160])
    return out

def scan(z, label):
    for n in z.namelist():
        if n.endswith('.class'):
            try: r = refs(z.read(n))
            except Exception: continue
            if r: print(label, n, sorted(set(r)))
        elif n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), label + '!' + n)
            except Exception: pass
for j in sorted(M.glob('*.jar')):
    scan(zipfile.ZipFile(j), j.name)
