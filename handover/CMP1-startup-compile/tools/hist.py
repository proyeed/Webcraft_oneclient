"""CMP1: per-second self time of frames matching each RX. usage: hist.py T0 T1 RX1 RX2 ..."""
import sys, pickle, collections, re
P = pickle.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup\logs\s21prof1.cpuprofile.s33.pkl', 'rb'))
OFF = 1.8; T0, T1 = float(sys.argv[1]), float(sys.argv[2]); RX = [re.compile(r) for r in sys.argv[3:]]
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
K = {i: key(n) for i, n in nodes.items()}
S, D = P['samples'], P['timeDeltas']; t = P['startTime']; ts = []
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
H = collections.defaultdict(lambda: [0.0] * len(RX))
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    for i, r in enumerate(RX):
        if r.search(K[s]): H[int(ts[k])][i] += dur[k]
for sec in sorted(H): print(sec, ' '.join('%6.0f' % v for v in H[sec]))
