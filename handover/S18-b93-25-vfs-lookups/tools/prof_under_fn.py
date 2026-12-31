"""S18: self time of everything below a JS function (by name@line:col substring) in a cpuprofile window.
usage: prof_under_fn.py <profile> <from_s> <to_s> <fn-substring> [N]"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8'))
a = float(sys.argv[2]) * 1e6; b = float(sys.argv[3]) * 1e6; focus = sys.argv[4]; N = int(sys.argv[5]) if len(sys.argv) > 5 else 30
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def nm(i):
    cf = nodes[i]['callFrame']
    return '%s@%s:%d:%d' % ((cf.get('functionName') or '(anon)')[:50], cf.get('scriptId'), cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
t = 0; W = 0.0; selfc = collections.Counter()
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    cur = sid; ch = []
    while cur is not None: ch.append(nm(cur)); cur = parent.get(cur)
    k = next((j for j, c in enumerate(ch) if focus in c), None)
    if k is None: continue
    W += dt; selfc[ch[0]] += dt
print('under %s: %.0f ms' % (focus, W)); [print('%8.0f %s' % (v, k)) for k, v in selfc.most_common(N)]
