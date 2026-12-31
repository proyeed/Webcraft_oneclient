"""Make a test subset JSON: the given jars (globs) plus every jar their fabric.mod.json 'depends' needs.
Usage: python subset.py out.json glob [glob ...]"""
import json, sys, zipfile, io, re
from pathlib import Path
MODS = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')

def meta(z):
    out = []
    try:
        out.append(json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False))
    except Exception:
        pass
    for n in z.namelist():
        if n.endswith('.jar'):
            try: out += meta(zipfile.ZipFile(io.BytesIO(z.read(n))))
            except Exception: pass
    return out

provides, needs = {}, {}
for j in sorted(MODS.glob('*.jar')):
    ms = meta(zipfile.ZipFile(j))
    ids = set()
    for m in ms:
        ids.add(m.get('id')); ids.update(m.get('provides', []))
    for i in ids: provides.setdefault(i, j.name)
    deps = set()
    for m in ms:
        deps.update(k for k in (m.get('depends') or {}) if k not in ('minecraft', 'java', 'fabricloader', 'fabric') and k not in ids)
    needs[j.name] = deps
want = []
for g in sys.argv[2:]:
    hits = sorted(MODS.glob(g)); assert hits, g
    want += [h.name for h in hits]
todo = list(want)
while todo:
    n = todo.pop()
    for d in needs.get(n, ()):
        p = provides.get(d)
        if p and p not in want: want.append(p); todo.append(p)
        elif not p and not d.startswith('fabric-'): print('missing dep', d, 'for', n)
Path(sys.argv[1]).write_text(json.dumps(want, indent=1))
print(len(want), want)
