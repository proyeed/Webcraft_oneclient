"""S30: self time of a function split by its caller chain (2 levels) in a .cpuprofile. usage: profpar.py a.cpuprofile fnName [b.cpuprofile]"""
import json, sys
def load(p, fn):
    d = json.load(open(p, encoding='utf-8'))
    nodes = {n['id']: n for n in d['nodes']}
    par = {}
    for n in d['nodes']:
        for c in n.get('children', []): par[c] = n['id']
    def nm(i): return (nodes[i]['callFrame']['functionName'] or '(anon)') if i in nodes else '-'
    out = {}
    for s, t in zip(d['samples'], d['timeDeltas']):
        if nm(s) != fn: continue
        p1 = par.get(s); p2 = par.get(p1) if p1 else None
        k = nm(p1) + ' <- ' + (nm(p2) if p2 else '-')
        out[k] = out.get(k, 0) + t
    return out
a = load(sys.argv[1], sys.argv[2]); b = load(sys.argv[3], sys.argv[2]) if len(sys.argv) > 3 else {}
for k in sorted(set(a) | set(b), key=lambda k: -max(a.get(k, 0), b.get(k, 0)))[:15]:
    print('%8.1f %8.1f  %s' % (a.get(k, 0) / 1000, b.get(k, 0) / 1000, k))
