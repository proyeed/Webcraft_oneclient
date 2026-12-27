"""LO1 portcheck.py DIR...: for every port entry in the JSON files under DIRs, find the jar class (top-level or nested jar)
whose bytes equal 'original'. Prints entry name, matching jar!class, or NO MATCH. Exit 1 if any entry has no match."""
import sys, json, base64, zipfile, io, glob, hashlib
from pathlib import Path
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
want = {}
for d in sys.argv[1:]:
    for f in sorted(Path(d).rglob('*.json')):
        j = json.load(open(f, encoding='utf-8'))
        for e in (j if isinstance(j, list) else [j]):
            want.setdefault(hashlib.sha1(base64.b64decode(e['original'])).hexdigest(), []).append((f.name, e['name'][:90]))
found = {}


def walk(z, pre):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), pre + n + '!')
            except Exception: pass
        elif n.endswith('.class'):
            h = hashlib.sha1(z.read(n)).hexdigest()
            if h in want: found[h] = pre + n


for jar in glob.glob(MODS + r'\*.jar'): walk(zipfile.ZipFile(jar), Path(jar).name + '!')
bad = 0
for h, es in want.items():
    for f, n in es:
        print(('OK   ' + found[h]) if h in found else 'NO MATCH', '|', f, '|', n)
        bad += h not in found
print('entries', sum(len(v) for v in want.values()), 'no match', bad)
sys.exit(1 if bad else 0)
