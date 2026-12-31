"""S33: for functions matching REGEX (by 'name @sID:line:col' key), list direct callers' self-time share and the
inclusive time of each matched function split by its direct parent.  usage: callers.py PROFILE OFFSET T0 T1 REGEX [N]
Also: 'under' mode: callers.py PROFILE OFFSET T0 T1 under:REGEX -> self time of everything below the outermost REGEX frame
grouped by function, and grouped into translator(s19)/bridge(s20)/compiled/GC/other."""
import sys, json, collections, re, pickle, os
prof, OFF, T0, T1, RX = sys.argv[1], float(sys.argv[2]), float(sys.argv[3]), float(sys.argv[4]), sys.argv[5]
N = int(sys.argv[6]) if len(sys.argv) > 6 else 25
cache = prof + '.s33.pkl'
cache = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'logs', os.path.basename(prof) + '.s33.pkl')
if os.path.exists(cache): P = pickle.load(open(cache, 'rb'))
else:
    P = json.load(open(prof)); P = {'nodes': P['nodes'], 'samples': P['samples'], 'timeDeltas': P['timeDeltas'], 'startTime': P['startTime']}
    pickle.dump(P, open(cache, 'wb'))
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
def grp(n):
    cf = n['callFrame']; f = cf['functionName']; sid = int(cf['scriptId'])
    if f == '(garbage collector)': return 'GC'
    if f.startswith('wasm'): return 'wasm'
    if sid == 19: return 'translator'
    if sid == 20: return 'bridge'
    if sid > 20 or f.startswith('jvm__'): return 'compiled'
    return 'other'
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
K = {i: key(n) for i, n in nodes.items()}
if RX.startswith('under:'):
    rx = re.compile(RX[6:]); U = collections.Counter(); Gp = collections.Counter(); tot = 0
    for k, s in enumerate(S):
        if not (T0 <= ts[k] < T1): continue
        j = s; hit = False; c = []
        while j is not None:
            c.append(j)
            if rx.search(K[j]): hit = True
            j = parent.get(j)
        if not hit: continue
        tot += dur[k]; U[K[s]] += dur[k]; Gp[grp(nodes[s])] += dur[k]
    print('under /%s/: %.0f ms' % (RX[6:], tot)); [print('%8.0f  %s' % (v, g)) for g, v in Gp.most_common()]
    [print('%8.0f  %s' % (v, g)) for g, v in U.most_common(N)]
    sys.exit()
rx = re.compile(RX); SP = collections.defaultdict(collections.Counter); IP = collections.defaultdict(collections.Counter)
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    if rx.search(K[s]): p = parent.get(s); SP[K[s]][K[p] if p else '-'] += dur[k]
    j = s; seen = set()
    while j is not None:
        if rx.search(K[j]) and K[j] not in seen:
            seen.add(K[j]); p = parent.get(j); IP[K[j]][K[p] if p else '-'] += dur[k]
        j = parent.get(j)
for f in sorted(IP, key=lambda f: -sum(IP[f].values()))[:8]:
    print('== %s  inclusive %.0f  self %.0f' % (f, sum(IP[f].values()), sum(SP[f].values())))
    print('  inclusive by parent:'); [print('    %7.0f  %s' % (v, p)) for p, v in IP[f].most_common(N)]
