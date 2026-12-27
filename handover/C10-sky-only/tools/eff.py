r"""C10: dump the class bytes b90-6 actually loads for the given mod jars (port entry wins over jar bytes; first entry per
original wins, b90-6 port order = B6\ports sorted dirs, B90 p1\ports sorted dirs, P90-4).
usage: eff.py OUTDIR jar1.jar [jar2.jar ...]   (jar names in input_mods; nested jars are scanned too)
Writes OUTDIR/<jar>/<class path>.class and OUTDIR/<jar>/PORTED.txt (classes replaced by a port, with the port name)."""
import sys, json, base64, zipfile, io, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
M = Path(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods')
dirs = sorted(p for p in (H / 'B6-b90-6' / 'ports').iterdir() if p.is_dir())
dirs += sorted(p for p in (H / 'B90-beta90' / 'p1' / 'ports').iterdir() if p.is_dir())
dirs += [H / 'P90-4-b90-start' / 'ports' / 'P90-4']
extra = [Path(x) for x in (sys.argv[3:] if False else [])]
ports = {}
for d in dirs:
    for f in sorted(d.glob('*.json')):
        try:
            j = json.load(open(f, encoding='utf-8'))
        except Exception as e:
            print('skip', f, e); continue
        for e in (j if isinstance(j, list) else [j]):
            if not isinstance(e, dict) or 'original' not in e: continue
            k = hashlib.sha1(base64.b64decode(e['original'])).hexdigest()
            ports.setdefault(k, (e.get('name', ''), f.name, base64.b64decode(e['ported'])))
print('port entries', len(ports))
out = Path(sys.argv[1])


def dump(zf, label):
    od = out / label; rep = []
    for n in zf.namelist():
        if n.endswith('.class'):
            b = zf.read(n); k = hashlib.sha1(b).hexdigest()
            if k in ports:
                rep.append(f'{n}\t{ports[k][1]}\t{ports[k][0]}'); b = ports[k][2]
            p = od / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(b)
        elif n.endswith('.json') or n.endswith('.fsh') or n.endswith('.vsh') or n.endswith('.glsl'):
            p = od / n; p.parent.mkdir(parents=True, exist_ok=True); p.write_bytes(zf.read(n))
        elif n.startswith('META-INF/jars/') and n.endswith('.jar'):
            dump(zipfile.ZipFile(io.BytesIO(zf.read(n))), label + '__' + n.split('/')[-1])
    if rep:
        od.mkdir(parents=True, exist_ok=True); (od / 'PORTED.txt').write_text('\n'.join(rep), encoding='utf-8')
    print(label, 'ported', len(rep))


for j in sys.argv[2:]:
    dump(zipfile.ZipFile(M / j), j)
