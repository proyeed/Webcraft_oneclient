"""S32: slice a cpuprofile to one window; write per-function self / inclusive (ms) as JSON, plus the
list of wasm function indices (OUT) and their IN index through the engine funcmap.
usage: slice.py PROFILE OFFSET_S T0 T1 OUTPREFIX FUNCMAP IN_IMPORTS"""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); T0, T1 = float(sys.argv[3]), float(sys.argv[4]); OUT = sys.argv[5]
fmap = {}
for l in open(sys.argv[6], encoding='utf8'):
    a, _, b = l.rstrip('\n').partition(':')
    if b.isdigit(): fmap[int(a)] = int(b) + int(sys.argv[7])
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; u = (cf.get('url') or '').rsplit('/', 1)[-1][:20]
    return '%s @%s:%d:%d' % (cf['functionName'] or '(anon)', u or 's' + str(cf['scriptId']), cf['lineNumber'], cf['columnNumber'])
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
chains = {}
def chain(i):
    if i not in chains:
        c = []; j = i
        while j is not None: c.append(j); j = parent.get(j)
        chains[i] = c
    return chains[i]
selft = collections.Counter(); inc = collections.Counter(); tot = 0
stacks = collections.Counter()  # leaf sample id -> ms (for later re-grouping)
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    tot += dur[k]; stacks[s] += dur[k]; selft[key(nodes[s])] += dur[k]; seen = set()
    for j in chain(s):
        kk = key(nodes[j])
        if kk not in seen: seen.add(kk); inc[kk] += dur[k]
json.dump({'total': tot, 'self': selft, 'inc': inc}, open(OUT + '.funcs.json', 'w'))
json.dump({'leaf_ms': {str(a): b for a, b in stacks.items()}}, open(OUT + '.leaves.json', 'w'))
w = set()
for kk in list(selft) + list(inc):
    m = re.match(r'wasm-function\[(\d+)\]', kk)
    if m: w.add(int(m.group(1)))
with open(OUT + '.wasmidx.txt', 'w') as f:
    for i in sorted(w):
        if i in fmap: f.write('%d\n' % fmap[i])
with open(OUT + '.wasmmap.txt', 'w') as f:
    for i in sorted(w): f.write('%d\t%s\n' % (i, fmap.get(i, '')))
print('total ms', tot, 'wasm funcs', len(w), 'mapped', sum(1 for i in w if i in fmap))
