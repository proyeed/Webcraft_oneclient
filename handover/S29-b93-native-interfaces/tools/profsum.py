"""S29: self time per function from a V8 .cpuprofile (top N), to compare two runs. usage: profsum.py a.cpuprofile [b.cpuprofile] [N]"""
import json, sys
def load(p):
    d = json.load(open(p, encoding='utf-8'))
    nodes = {n['id']: n for n in d['nodes']}
    dt = d.get('timeDeltas', []); samples = d.get('samples', [])
    self_ = {}
    for s, t in zip(samples, dt):
        n = nodes[s]; cf = n['callFrame']
        k = '%s %s' % (cf['functionName'] or '(anon)', 'tr' if 'translator' in cf['url'] else cf['url'].split('\\')[-1].split('/')[-1])
        self_[k] = self_.get(k, 0) + t
    return self_
a = load(sys.argv[1]); b = load(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2].endswith('.cpuprofile') else None
N = int(sys.argv[-1]) if sys.argv[-1].isdigit() else 25
keys = set(a) | (set(b) if b else set())
rows = sorted(keys, key=lambda k: -(max(a.get(k, 0), (b or {}).get(k, 0))))[:N]
print('total ms', sum(a.values()) / 1000, (sum(b.values()) / 1000) if b else '')
for k in rows:
    print('%9.1f %9.1f  %s' % (a.get(k, 0) / 1000, (b or {}).get(k, 0) / 1000, k[:150]))
if b:
    print('--- biggest increases b - a')
    for k in sorted(keys, key=lambda k: -((b.get(k, 0)) - a.get(k, 0)))[:15]:
        print('%9.1f %9.1f  %s' % (a.get(k, 0) / 1000, b.get(k, 0) / 1000, k[:150]))
