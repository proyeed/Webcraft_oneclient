"""S16: self time and leaf stacks in a time window of a .cpuprofile.
usage: prof_win.py <file> <from_s> <to_s> [N] [must_contain]   (seconds since profile start)"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); a = float(sys.argv[2]) * 1e6; b = float(sys.argv[3]) * 1e6
N = int(sys.argv[4]) if len(sys.argv) > 4 else 40; must = sys.argv[5] if len(sys.argv) > 5 else None
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def name(n):
    cf = n['callFrame']; return '%s:%s:%s' % ((cf.get('functionName') or '(anon)')[:60], cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
t = 0; selfms = collections.Counter(); st = collections.Counter(); tot = collections.Counter(); W = 0.0
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    chain = []; cur = sid
    while cur is not None: chain.append(name(nodes[cur])); cur = parent.get(cur)
    if must and not any(must in c for c in chain): continue
    if any(c.startswith('stepTrip:') or c.startswith('Ol:') for c in chain): continue
    W += dt; selfms[chain[0]] += dt; st[' < '.join(chain[:7])] += dt
    for c in set(chain): tot[c] += dt
print('window ms', round(W))
print('== self'); [print('%8.0f %s' % (v, k)) for k, v in selfms.most_common(N)]
print('== total'); [print('%8.0f %s' % (v, k)) for k, v in tot.most_common(N)]
print('== stacks'); [print('%8.0f %s' % (v, k)) for k, v in st.most_common(30)]

