"""Dump the Polydium projection ports from B90 p1 ports (the dir every b93 build loads) and javap them."""
import json, base64, os, subprocess
P = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\p1\ports\14-d-nopolydium\000-v29-ports-nopolydium.json'
OUT = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-17-squish2\tmp'
os.makedirs(OUT, exist_ok=True)
d = json.load(open(P, encoding='utf-8'))
items = d if isinstance(d, list) else d.get('entries', d)
for i, e in enumerate(items):
    n = e.get('name', '')
    if 'projection ring' in n or 'level projection buffer' in n:
        print('##', n)
        for k in ('ported', 'portedBytes', 'bytes'):
            if k in e and isinstance(e[k], str):
                b = base64.b64decode(e[k]); f = os.path.join(OUT, 'port%d.class' % i); open(f, 'wb').write(b)
                r = subprocess.run(['javap', '-p', '-c', f], capture_output=True, text=True)
                print('\n'.join(l for l in r.stdout.splitlines() if any(x in l for x in ('class ', 'void ', 'invoke', 'getfield', 'putfield', 'Field', 'boolean')))[:3500])
                break
        print('keys', list(e.keys()))
