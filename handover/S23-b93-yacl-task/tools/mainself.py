"""S23: main-thread (non-Sa) self time inside a window of a .cpuprofile, by function and by 3-frame chain.
usage: mainself.py PROFILE T0 T1   (seconds since profile start)"""
import sys, json, collections
P = json.load(open(sys.argv[1])); w0 = float(sys.argv[2]) * 1e6; w1 = float(sys.argv[3]) * 1e6
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(i):
    cf = nodes[i]['callFrame']; return '%s@%d:%d' % (cf['functionName'] or '(anon)', cf['lineNumber'], cf['columnNumber'])
S, D = P['samples'], P['timeDeltas']; t = P['startTime']; ts = []
for d in D: t += d; ts.append(t - P['startTime'])
tot = sa = 0; selft = collections.Counter(); ch = collections.Counter(); incl = collections.Counter()
for k, s in enumerate(S):
    if not (w0 <= ts[k] < w1): continue
    dt = (D[k + 1] if k + 1 < len(D) else 0) / 1000.0; tot += dt
    c = []; j = s
    while j is not None: c.append(key(j)); j = parent.get(j)
    if any(x.startswith('Sa@') or x.startswith('q.stepBackgroundThreads') or x.startswith('stepBackgroundThreads') for x in c): sa += dt; continue
    selft[c[0]] += dt; ch[' < '.join(c[:4])] += dt
    for x in set(c): incl[x] += dt
print('window %.0f ms, background-stepping %.0f ms, main rest %.0f ms' % (tot, sa, tot - sa))
print('== self'); [print('%8.0f %s' % (v, x)) for x, v in selft.most_common(30)]
print('== chains'); [print('%8.0f %s' % (v, x)) for x, v in ch.most_common(25)]
print('== inclusive'); [print('%8.0f %s' % (v, x)) for x, v in incl.most_common(40)]
