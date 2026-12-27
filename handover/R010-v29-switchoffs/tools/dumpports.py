r"""dumpports.py PATTERN OUTDIR : write original/ported class bytes of every port entry whose name matches PATTERN
(regex), from all port folders build5 uses, as OUTDIR\<n>-orig.class / <n>-port.class, and print the names."""
import sys, json, re, base64
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
dirs = [H / 'R010-v29-switchoffs' / 'ports'] + sorted(p for p in (H / 'LO1-leftout-mixins' / 'ports').iterdir() if p.is_dir()) \
    + sorted(p for p in (H / 'B90-beta90' / 'p1' / 'ports').iterdir() if p.is_dir()) + [H / 'P90-4-b90-start' / 'ports' / 'P90-4']
pat = re.compile(sys.argv[1]); out = Path(sys.argv[2]); out.mkdir(parents=True, exist_ok=True); n = 0
for d in dirs:
    for f in sorted(d.glob('*.json')):
        j = json.loads(f.read_text(encoding='utf-8'))
        for e in (j if isinstance(j, list) else [j]):
            if pat.search(e.get('name', '')):
                n += 1
                (out / ('%02d-orig.class' % n)).write_bytes(base64.b64decode(e['original']))
                (out / ('%02d-port.class' % n)).write_bytes(base64.b64decode(e['ported']))
                print(n, f.parent.name + '\\' + f.name, '|', e['name'][:150])
