"""S16: time under the innermost frame named FN, minus frames under EXCL; grouped by FN's direct child and by leaf (self) frame.
usage: prof_under.py <file> <FN> [EXCL] [N]"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); fn = sys.argv[2]; ex = sys.argv[3] if len(sys.argv) > 3 else 'stepTrip'; N = int(sys.argv[4]) if len(sys.argv) > 4 else 30
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def nm(i):
    cf = nodes[i]['callFrame']; return '%s:%s:%s' % ((cf.get('functionName') or '(anon)')[:60], cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
kid = collections.Counter(); leaf = collections.Counter(); path2 = collections.Counter(); T = E = 0.0
for i, sid in enumerate(p['samples']):
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    ch = []; cur = sid
    while cur is not None: ch.append(nm(cur)); cur = parent.get(cur)
    k = next((j for j, c in enumerate(ch) if c.startswith(fn + ':')), None)
    if k is None: continue
    T += dt
    if any(c.startswith(ex + ':') for c in ch[:k]): E += dt; continue
    kid[ch[k - 1] if k > 0 else '(self)'] += dt; leaf[ch[0]] += dt; path2[' > '.join(reversed(ch[max(0, k - 4):k]))] += dt
print('%s total %.0f ms, under %s %.0f ms, rest %.0f ms' % (fn, T, ex, E, T - E))
print('== direct child'); [print('%8.0f %s' % (v, x)) for x, v in kid.most_common(N)]
print('== leaf'); [print('%8.0f %s' % (v, x)) for x, v in leaf.most_common(N)]
print('== 4 frames below'); [print('%8.0f %s' % (v, x)) for x, v in path2.most_common(N)]
