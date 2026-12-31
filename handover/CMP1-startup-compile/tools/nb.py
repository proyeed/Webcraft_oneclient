"""CMP1: for frames matching RX: self, inclusive, parents and children (inclusive) in window. usage: nb.py T0 T1 RX"""
import sys, pickle, collections, re
P = pickle.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup\logs\s21prof1.cpuprofile.s33.pkl', 'rb'))
OFF = 1.8; T0, T1 = float(sys.argv[1]), float(sys.argv[2]); RX = re.compile(sys.argv[3])
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
K = {i: key(n) for i, n in nodes.items()}
S, D = P['samples'], P['timeDeltas']; t = P['startTime']; ts = []
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
SELF = 0; INC = 0; PAR = collections.Counter(); CH = collections.Counter()
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    j = s; prev = None
    while j is not None:
        if RX.search(K[j]):
            INC += dur[k]
            if j == s: SELF += dur[k]
            p = parent.get(j); PAR[K[p] if p else '-'] += dur[k]
            if prev is not None: CH[K[prev]] += dur[k]
            break
        prev = j; j = parent.get(j)
print('self %.0f inclusive %.0f' % (SELF, INC))
print('parents:'); [print('  %7.0f %s' % (v, g)) for g, v in PAR.most_common(8)]
print('children:'); [print('  %7.0f %s' % (v, g)) for g, v in CH.most_common(15)]
