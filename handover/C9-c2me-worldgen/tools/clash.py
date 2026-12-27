"""C9 clash check: does any C9 entry share its original class bytes (or its class name) with an entry in b90-6's port roots?"""
import base64, json, glob, os, struct
from pathlib import Path
C9 = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c9-b90'
G = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
ROOTS = [G + r'\B6-b90-6\ports', G + r'\B90-beta90\p1\ports', G + r'\P90-4-b90-start\ports\P90-4', r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c8-b90']
def cname(b):  # this_class name from class bytes
    import io
    i = 10; n = struct.unpack('>H', b[8:10])[0]; pool = [None]*n; k = 1
    while k < n:
        t = b[i]
        if t == 1: l = struct.unpack('>H', b[i+1:i+3])[0]; pool[k] = b[i+3:i+3+l].decode('utf8', 'replace'); i += 3 + l
        elif t in (3, 4): i += 5
        elif t in (5, 6): i += 9; k += 1
        elif t in (7, 8, 16, 19, 20): pool[k] = ('ref', struct.unpack('>H', b[i+1:i+3])[0]); i += 3
        elif t in (9, 10, 11, 12, 17, 18): i += 5
        elif t == 15: i += 4
        else: raise ValueError(t)
        k += 1
    i += 2; this = struct.unpack('>H', b[i:i+2])[0]; return pool[pool[this][1]]
mine = {}
for f in glob.glob(C9 + r'\*.json'):
    for e in json.load(open(f, encoding='utf-8')):
        o = base64.b64decode(e['original']); p = base64.b64decode(e['ported'])
        mine[cname(o)] = (os.path.basename(f), e['original'], struct.unpack('>H', o[6:8])[0], struct.unpack('>H', p[6:8])[0])
hits = 0
for r in ROOTS:
    for f in glob.glob(r + r'\**\*.json', recursive=True):
        try: es = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if isinstance(es, dict): es = [es]
        for e in es:
            if not isinstance(e, dict) or 'original' not in e: continue
            try: n = cname(base64.b64decode(e['original']))
            except Exception: continue
            if n in mine: hits += 1; print('CLASH', mine[n][0], n, '<->', f, e.get('name', '')[:80])
for n, v in sorted(mine.items()): print('%-70s orig v%d ported v%d  %s' % (n, v[2], v[3], v[0]))
print('clashes', hits)