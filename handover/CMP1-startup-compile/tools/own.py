"""CMP1: own-cost of a frame: self time of samples whose NEAREST ancestor matching STOP regex is a frame matching TARGET.
usage: own.py T0 T1 TARGET STOP [N]"""
import sys, pickle, collections, re
P = pickle.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup\logs\s21prof1.cpuprofile.s33.pkl', 'rb'))
OFF = 1.8; T0, T1 = float(sys.argv[1]), float(sys.argv[2]); TG = re.compile(sys.argv[3]); ST = re.compile(sys.argv[4]); N = int(sys.argv[5]) if len(sys.argv) > 5 else 30
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
K = {i: key(n) for i, n in nodes.items()}
S, D = P['samples'], P['timeDeltas']; t = P['startTime']; ts = []
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
U = collections.Counter(); tot = 0; outer = 0
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    j = s; hit = False
    while j is not None:
        kj = K[j]
        if TG.search(kj): hit = True; break
        if ST.search(kj) and j != s: break
        j = parent.get(j)
    if hit: tot += dur[k]; U[K[s]] += dur[k]
print('own cost of /%s/ (stopping at /%s/): %.0f ms' % (sys.argv[3], sys.argv[4], tot))
for g, v in U.most_common(N): print('%8.0f  %s' % (v, g))
