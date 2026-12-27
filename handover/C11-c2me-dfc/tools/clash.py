"""C11 clash check: does any C11 entry replace a class (by this_class name of its original bytes) that another entry in
the b90 / b93 port roots, the other webcraft-C port folders (C8, C9, C10, C12), or W2/W3's entries also replaces?"""
import base64, json, glob, os, struct
C11 = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c11'
G = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
WC = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C'
ROOTS = [G + r'\B6-b90-6\ports', G + r'\B7-b90-7\ports', G + r'\B8-b93\ports', G + r'\B90-beta90\p1\ports', G + r'\P90-4-b90-start\ports\P90-4',
         G + r'\W2-worldgen-compilers\entries', G + r'\W3-c2me-worlds\entries'] + [d for d in glob.glob(WC + r'\ports*') if os.path.basename(d) != 'ports-c11']
def cname(b):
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
for f in glob.glob(C11 + r'\*.json'):
    for e in json.load(open(f, encoding='utf-8')):
        mine[cname(base64.b64decode(e['original']))] = os.path.basename(f)
hits = 0; scanned = 0
for r in ROOTS:
    for f in glob.glob(r + r'\**\*.json', recursive=True):
        try: es = json.load(open(f, encoding='utf-8'))
        except Exception: continue
        if isinstance(es, dict): es = [es]
        if not isinstance(es, list): continue
        for e in es:
            if not isinstance(e, dict) or 'original' not in e: continue
            try: n = cname(base64.b64decode(e['original']))
            except Exception: continue
            scanned += 1
            if n in mine: hits += 1; print('CLASH', mine[n], n, '<->', f, e.get('name', '')[:80])
for n, v in sorted(mine.items()): print('%-75s %s' % (n, v))
print('roots', len(ROOTS), 'entries scanned', scanned, 'clashes', hits)
