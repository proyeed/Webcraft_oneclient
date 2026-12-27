"""Summarize a .cpuprofile from p13-run.py: self and total time per function, and time per S13 window.
usage: prof_top.py <file.cpuprofile> [N]"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); N = int(sys.argv[2]) if len(sys.argv) > 2 else 40
nodes = {n['id']: n for n in p['nodes']}
parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
samples, deltas = p.get('samples', []), p.get('timeDeltas', [])
selfms = collections.Counter(); totms = collections.Counter()
def name(n):
    cf = n['callFrame']; fn = cf.get('functionName') or '(anonymous)'
    url = cf.get('url', ''); short = url.rsplit('/', 1)[-1][:40]
    return '%s [%s:%s]' % (fn, short, cf.get('lineNumber', -1) + 1)
for i, sid in enumerate(samples):
    dt = (deltas[i + 1] if i + 1 < len(deltas) else 0) / 1000.0
    n = nodes[sid]; selfms[name(n)] += dt
    seen = set(); cur = sid
    while cur is not None:
        k = name(nodes[cur])
        if k not in seen: totms[k] += dt; seen.add(k)
        cur = parent.get(cur)
total = sum((deltas[i] for i in range(1, len(deltas))), 0) / 1000.0
print('profile span %.1f s, %d samples' % (total / 1000.0, len(samples)))
print('== top %d by self time (ms)' % N)
for k, v in selfms.most_common(N): print('%10.0f  %5.1f%%  %s' % (v, 100 * v / max(1, total), k))
print('== top %d by total time (ms), excluding (root)/(program)/(idle)' % N)
for k, v in [x for x in totms.most_common(N + 5) if not x[0].startswith('(')][:N]: print('%10.0f  %5.1f%%  %s' % (v, 100 * v / max(1, total), k))
print('== known engine functions: stepBgFiber = interpreted background threads (Sa), jvm__N = compiled Java methods; idle = page free')
