"""SPL1: compare effective-bytes sha256 of CMP2's analyzed plugin classes: CMP2-alone (b93-32) vs combined b93-33s."""
import json
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
LOG = H + r'\SPL1-b93-33-splits\logs\harness'
def load(p):
    d = {}
    for l in open(p, encoding='utf-8', errors='replace'):
        l = l.strip()
        if l.startswith('{') and '"effective"' in l:
            j = json.loads(l); d[j['name']] = j['effective']
    return d
a = load(H + r'\CMP2-warm-weave\logs\effbytes.txt')
for v in 'LP':
    b = load(LOG + r'\CMP2-effbytes-' + v + '.txt')
    diff = [k for k in a if a[k] != b.get(k)]
    print(v, 'classes', len(b), 'of', len(a), '; effective sha256 differing from CMP2-alone effbytes.txt:', diff)
