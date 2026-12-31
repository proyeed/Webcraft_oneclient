"""Bisect helper (test only, never shipped): copy the C2ME fat jar without some nested module jars, into H\\testjars.
fabric.mod.json's "jars" list is filtered the same way. Usage: python c2me_without.py <out name> <module substring>...
e.g. python c2me_without.py c2me-nochunksystem.jar rewrites-chunk-system"""
import sys, json, zipfile, glob
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W2-worldgen-compilers')
src = glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-*.jar')[0]
out = H / 'testjars' / sys.argv[1]; out.parent.mkdir(exist_ok=True)
drop = sys.argv[2:]
zi = zipfile.ZipFile(src)
with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zo:
    for n in zi.namelist():
        if n.endswith('.jar') and any(d in n for d in drop):
            print('dropped', n); continue
        b = zi.read(n)
        if n == 'fabric.mod.json':
            j = json.loads(b)
            j['jars'] = [e for e in j.get('jars', []) if not any(d in e['file'] for d in drop)]
            b = json.dumps(j, indent=2).encode()
        zo.writestr(n, b)
print('wrote', out)
