"""Compile-time only: copy a Webcraft 26.3 class into ports/aw-classes with the named fields made public, the way a mod's
access widener makes them at run time (javac cannot see access wideners). Never shipped.
Usage: python aw_stub.py <a/b/C> <field> [<field> ...]"""
import sys, os, struct
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'ports', 'aw-classes')
cls, fields = sys.argv[1], set(sys.argv[2:])
for base in ('port/' + cls, cls):
    p = os.path.join(E, base.replace('/', os.sep) + '.class')
    if os.path.exists(p): break
b = bytearray(open(p, 'rb').read())
n = struct.unpack('>H', b[8:10])[0]; i = 10; k = 1; utf = {}
while k < n:
    t = b[i]
    if t == 1:
        l = struct.unpack('>H', b[i + 1:i + 3])[0]; utf[k] = b[i + 3:i + 3 + l].decode('utf-8', 'replace'); i += 3 + l
    elif t in (3, 4): i += 5
    elif t in (5, 6): i += 9; k += 1
    elif t in (7, 8, 16, 19, 20): i += 3
    elif t in (9, 10, 11, 12, 17, 18): i += 5
    elif t == 15: i += 4
    k += 1
i += 6  # access, this, super
ni = struct.unpack('>H', b[i:i + 2])[0]; i += 2 + 2 * ni
nf = struct.unpack('>H', b[i:i + 2])[0]; i += 2
for _ in range(nf):
    acc, name = struct.unpack('>HH', b[i:i + 4])
    if utf.get(name) in fields:
        acc = (acc & ~0x0006) | 0x0001; b[i:i + 2] = struct.pack('>H', acc); print('public', utf[name])
    na = struct.unpack('>H', b[i + 6:i + 8])[0]; i += 8
    for _ in range(na):
        l = struct.unpack('>I', b[i + 2:i + 6])[0]; i += 6 + l
out = os.path.join(OUT, cls.replace('/', os.sep) + '.class')
os.makedirs(os.path.dirname(out), exist_ok=True); open(out, 'wb').write(b); print('wrote', out)
