"""C12: does any other port entry (B8-b93 ports, B6-b90-6 ports, B90 p1 ports, P90-4, ports-c9-b90, every
webcraft-C ports-* folder) carry the same original class as a C12 entry? reapply keeps the first entry per original."""
import json, hashlib, base64
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'); W = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C')
mine = {}
for f in (W / 'ports-c12').glob('*.json'):
    for e in json.loads(f.read_text(encoding='utf-8')): mine[hashlib.sha256(base64.b64decode(e['original'])).hexdigest()] = f.name
roots = [H / 'B8-b93' / 'ports', H / 'B6-b90-6' / 'ports', H / 'B90-beta90' / 'p1' / 'ports', H / 'P90-4-b90-start' / 'ports'] + [d for d in W.iterdir() if d.is_dir() and d.name.startswith('ports') and d.name != 'ports-c12']
seen = 0; hits = []
for r in roots:
    for f in r.rglob('*.json'):
        try: es = json.loads(f.read_text(encoding='utf-8'))
        except Exception: continue
        if not isinstance(es, list): continue
        for e in es:
            if not isinstance(e, dict) or 'original' not in e: continue
            seen += 1
            h = hashlib.sha256(base64.b64decode(e['original'])).hexdigest()
            if h in mine: hits.append((mine[h], str(f)))
print('C12 entries', len(mine), '; other entries scanned', seen)
for m, f in sorted(set(hits)): print('same original:', m, '<->', f)
print('clashes', len(set(hits)))
