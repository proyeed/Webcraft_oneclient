"""RL2: stack-path view. For samples in [T0,T1) whose stack matches ROOT, collapse each stack to the
frames below ROOT, keeping only named wasm frames, r/jvm__ frames and boundary markers, and count ms per
collapsed path (top N), plus per 'hooked edge' (wasm frame directly above wasm-to-js -> r -> jvm__).
usage: paths.py PROFILE OFFSET T0 T1 PREFIX ROOT_REGEX [N]"""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); T0, T1 = float(sys.argv[3]), float(sys.argv[4]); pre = sys.argv[5]
ROOT = re.compile(sys.argv[6]); N = int(sys.argv[7]) if len(sys.argv) > 7 else 30
o2i = {}
for l in open(pre + '.wasmmap.txt'):
    a, b = l.rstrip('\n').split('\t')
    if b: o2i[int(a)] = int(b)
nm = {}
for l in open(pre + '.wasmnames.txt', encoding='utf8'):
    a, b = l.rstrip('\n').split('\t', 1); nm[int(a)] = b
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
kc = {}
def key(i):
    if i in kc: return kc[i]
    cf = nodes[i]['callFrame']; f = cf['functionName'] or '(anon)'
    m = re.match(r'wasm-function\[(\d+)\]', f)
    if m: k = 'W:' + nm.get(o2i.get(int(m.group(1))), '?' + m.group(1))
    else: k = '%s@s%s' % (f, cf['scriptId'])
    kc[i] = k; return k
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
EDGE = collections.Counter(); EDGESELF = collections.Counter(); tot = 0
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    ch = []; j = s
    while j is not None: ch.append(j); j = parent.get(j)
    ks = [key(x) for x in ch]
    hit = [i for i, x in enumerate(ks) if ROOT.search(x)]
    if not hit: continue
    tot += dur[k]
    below = ks[:hit[-1]][::-1]  # root -> leaf
    # hooked edges: W:x, wasm-to-js, r  (first such edge from root side = outermost hook)
    seen = set()
    for i in range(len(below) - 2):
        if below[i + 1].startswith('wasm-to-js') and below[i + 2].startswith('r@'):
            e = below[i]
            if e not in seen: seen.add(e); EDGE[e] += dur[k]
    # innermost hook gets self
    for i in range(len(below) - 3, -1, -1):
        if below[i + 1].startswith('wasm-to-js') and below[i + 2].startswith('r@'):
            EDGESELF[below[i]] += dur[k]; break
print('under /%s/ %.0f ms' % (sys.argv[6], tot))
print('-- hooked engine methods (inclusive of the hook call, outermost counted once)')
for e, v in EDGE.most_common(N): print('%8.0f  %s' % (v, e))
print('-- innermost hooked method per sample')
for e, v in EDGESELF.most_common(N): print('%8.0f  %s' % (v, e))
