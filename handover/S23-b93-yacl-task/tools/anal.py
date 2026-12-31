"""S21: whole-start profile summary. usage: anal.py PROFILE OFFSET_S [LOBBY_S] [N=25]
OFFSET_S = seconds after Chrome start at which the profiler started (prof.py stdout 'profiler started at X s').
LOBBY_S  = seconds after Chrome start of the lobby screen (lobbytime.py); the 'after' window ends there.
Finds the lobby-build task as the longest stretch with no (idle) sample (main thread), then prints, for
before / task / after: total, top self time, and top inclusive time per function (each sample counted once per function)."""
import sys, json, collections
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2])
LOB = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9; N = int(sys.argv[4]) if len(sys.argv) > 4 else 25
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; u = (cf.get('url') or '').rsplit('/', 1)[-1][:20]
    return '%s @%s:%d:%d' % (cf['functionName'] or '(anon)', u or 's' + str(cf['scriptId']), cf['lineNumber'], cf['columnNumber'])
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
idle = {nid for nid, n in nodes.items() if n['callFrame']['functionName'] in ('(idle)',)}
# longest stretch without idle
best = (0, 0, 0); st = None
for k, s in enumerate(S):
    if s in idle:
        if st is not None and ts[k] - ts[st] > best[0]: best = (ts[k] - ts[st], st, k)
        st = None
    elif st is None: st = k
a, b = ts[best[1]], ts[best[2]]
print('profile %.1f-%.1f s after chrome start; longest non-idle stretch %.1f s from %.1f to %.1f' % (ts[0], ts[-1], best[0], a, b))
kc = {}; chains = {}
def chain(i):
    if i in chains: return chains[i]
    c = []; j = i
    while j is not None:
        c.append(j); j = parent.get(j)
    chains[i] = c; return c
W = [(x.split('=')[0], float(x.split('=')[1].split(':')[0]), float(x.split('=')[1].split(':')[1])) for x in sys.argv[5:]] or [('before', 0, a), ('task', a, b), ('after', b, LOB)]
for name, w0, w1 in W:
    selft = collections.Counter(); inc = collections.Counter(); tot = 0; idl = 0
    for k, s in enumerate(S):
        if not (w0 <= ts[k] < w1): continue
        tot += dur[k]
        if s in idle: idl += dur[k]; continue
        selft[key(nodes[s])] += dur[k]
        seen = set()
        for j in chain(s):
            kk = key(nodes[j])
            if kk not in seen: seen.add(kk); inc[kk] += dur[k]
    print('\n===== %s: %.1f-%.1f s, %.0f ms total, %.0f ms idle' % (name, w0, min(w1, ts[-1]), tot, idl))
    print('-- self'); [print('%9.0f  %s' % (v, k)) for k, v in selft.most_common(N)]
    print('-- inclusive'); [print('%9.0f  %s' % (v, k)) for k, v in inc.most_common(N + 15)]
