"""S33: slice a .cpuprofile to one window and rank it.
usage: slice.py PROFILE OFFSET_S T0 T1 [N=40]   (seconds after Chrome start; OFFSET_S = profiler start)
Prints: group self time (same groups as S21 groups.py), top self, top inclusive, and for the main
translator-runtime functions the share of their self time per nearest compiled caller (jvm__ frame)."""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); T0 = float(sys.argv[3]); T1 = float(sys.argv[4])
N = int(sys.argv[5]) if len(sys.argv) > 5 else 40
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']
    return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
def grp(n):
    cf = n['callFrame']; f = cf['functionName']; sid = str(cf['scriptId'])
    if f == '(garbage collector)': return 'GC'
    if f in ('(program)', '(idle)', '(root)'): return f
    if f.startswith('wasm-function') or cf.get('url', '').startswith('wasm'): return 'wasm engine'
    if f.startswith('jvm__'): return 'compiled mod/game code (jvm__)'
    if sid == '19': return 'translator runtime (s19)'
    if sid == '20': return 'bridge (s20)'
    if f.startswith('js-to-wasm') or f.startswith('wasm-to-js'): return 'wasm<->js boundary'
    if sid == '0': return 'V8 builtins'
    if int(sid) > 20: return 'compiled mod/game code (jvm__)'
    return 'other (s%s)' % sid
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
chains = {}
def chain(i):
    if i in chains: return chains[i]
    c = []; j = i
    while j is not None: c.append(j); j = parent.get(j)
    chains[i] = c; return c
G = collections.Counter(); SELF = collections.Counter(); INC = collections.Counter(); tot = 0
CALLER = collections.defaultdict(collections.Counter)  # self fn -> nearest jvm__ caller
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    d = dur[k]; tot += d; n = nodes[s]; G[grp(n)] += d; kk = key(n); SELF[kk] += d
    seen = set(); near = None
    for j in chain(s):
        kj = key(nodes[j])
        if near is None and j != s and nodes[j]['callFrame']['functionName'].startswith('jvm__'): near = nodes[j]['callFrame']['functionName']
        if kj not in seen: seen.add(kj); INC[kj] += d
    CALLER[kk][near or '(no compiled caller)'] += d
print('window %.1f-%.1f s after Chrome start: %.0f ms sampled' % (T0, T1, tot))
print('== groups'); [print('%8.0f ms %5.1f%%  %s' % (v, 100 * v / tot, k)) for k, v in G.most_common()]
print('== top self'); [print('%8.0f  %s' % (v, k)) for k, v in SELF.most_common(N)]
print('== top inclusive'); [print('%8.0f  %s' % (v, k)) for k, v in INC.most_common(N + 20)]
print('== nearest compiled caller of the top translator self functions')
for kk, v in SELF.most_common(N):
    if '@s19:' not in kk and '@s20:' not in kk: continue
    print('-- %.0f  %s' % (v, kk)); [print('      %7.0f  %s' % (x, c[:150])) for c, x in CALLER[kk].most_common(6)]

