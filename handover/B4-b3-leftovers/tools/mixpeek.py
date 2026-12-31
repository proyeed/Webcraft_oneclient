"""Compare mixdecl.json names with the run's targetNames for one mod (read-only). Usage: mixpeek.py <log> <mod>"""
import sys, json, os
H = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
decl = json.load(open(os.path.join(H, 'logs', 'mixdecl.json')))
c = [x for x in decl if x['mod'] == sys.argv[2]][0]
print({k: (v[:3] if isinstance(v, list) else v) for k, v in c.items()})
lines = open(sys.argv[1], encoding='utf-8', errors='replace').read().splitlines()
d = [json.loads(l[5:]) for l in lines if l.startswith('EVAL {"errors"')][0]
tn = [n for n in d['targetNames'] if sys.argv[2].replace('_', '')[:6] in n.replace('_', '')]
print(len(tn), tn[:5])
