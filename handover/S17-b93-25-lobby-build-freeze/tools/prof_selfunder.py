"""S17: self time (by function, with 3 parent frames) of samples whose stack contains a Java method name substring.
usage: prof_selfunder.py <profile> <dump.json> <from_s> <to_s> <java substring> [N]"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); ln = json.load(open(sys.argv[2], encoding='utf-8'))['ln']
a = float(sys.argv[3]) * 1e6; b = float(sys.argv[4]) * 1e6; want = sys.argv[5]; N = int(sys.argv[6]) if len(sys.argv) > 6 else 40
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def nm(i):
    cf = nodes[i]['callFrame']; f = cf.get('functionName') or '(anon)'
    if f.startswith('jvm__'): return 'J:' + ln.get(f, f).split(' (')[0].rsplit('/', 1)[-1][:80]
    return '%s:%d:%d' % (f[:40], cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
t = 0; T = 0.0; s1 = collections.Counter(); s4 = collections.Counter()
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    ch = []; cur = sid
    while cur is not None: ch.append(cur); cur = parent.get(cur)
    names = [nm(c) for c in ch]
    if any(x.startswith('stepTrip:') or x.startswith('Ol:') for x in names): continue
    if not any(want in x for x in names if x.startswith('J:')): continue
    T += dt; s1[names[0]] += dt; s4[' < '.join(names[:5])] += dt
print('%s: %.0f ms' % (want, T))
print('== self'); [print('%8.0f %s' % (v, k)) for k, v in s1.most_common(N)]
print('== self+4'); [print('%8.0f %s' % (v, k)) for k, v in s4.most_common(25)]
