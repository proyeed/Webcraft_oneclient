"""S20: read a .cpuprofile. usage: cpu.py PROFILE [ROOTRE] [N=40] [T0 T1 (s since profile start)]
Prints top self time overall (or inside the [T0,T1] window), then, if ROOTRE given, the inclusive time under the outermost
frames whose functionName matches ROOTRE, with self time of everything below them grouped by function and by direct child."""
import sys, json, re, collections
P = json.load(open(sys.argv[1]))
rootre = re.compile(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] != '-' else None
N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
w0 = float(sys.argv[4]) * 1e6 if len(sys.argv) > 4 else None; w1 = float(sys.argv[5]) * 1e6 if len(sys.argv) > 5 else None
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; u = 's' + str(cf['scriptId'])
    return '%s @%s:%d:%d' % (cf['functionName'] or '(anon)', u, cf['lineNumber'], cf['columnNumber'])
samples, deltas = P['samples'], P['timeDeltas']
t = P['startTime']; ts = []
for d in deltas: t += d; ts.append(t)
start = P['startTime']
selft = collections.Counter(); under = collections.Counter(); child = collections.Counter(); tot = 0.0; rootT = 0.0
chain_cache = {}
def chain(i):
    if i in chain_cache: return chain_cache[i]
    c = []; j = i
    while j is not None: c.append(j); j = parent.get(j)
    chain_cache[i] = c; return c
for k in range(len(samples)):
    dt = (deltas[k + 1] if k + 1 < len(deltas) else 0) / 1000.0  # ms
    rel = ts[k] - start
    if w0 is not None and (rel < w0 or rel > w1): continue
    s = samples[k]; tot += dt; selft[key(nodes[s])] += dt
    if rootre:
        c = chain(s); r = None
        for idx in range(len(c) - 1, -1, -1):
            if rootre.search(key(nodes[c[idx]])): r = idx; break
        if r is not None:
            rootT += dt; under[key(nodes[s])] += dt
            child[key(nodes[c[r - 1]]) if r > 0 else '(self)'] += dt
print('window total %.0f ms, samples %d' % (tot, len(samples)))
print('== top self'); [print('%9.1f ms  %s' % (v, k)) for k, v in selft.most_common(N)]
if rootre:
    print('== under /%s/: %.1f ms' % (rootre.pattern, rootT))
    print('-- self time below'); [print('%9.1f ms  %s' % (v, k)) for k, v in under.most_common(N)]
    print('-- by direct child'); [print('%9.1f ms  %s' % (v, k)) for k, v in child.most_common(N)]

