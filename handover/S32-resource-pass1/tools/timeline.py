"""S32: per-second timeline of phase markers (first matching named frame from the leaf side) in a window.
usage: timeline.py PROFILE OFFSET_S T0 T1 PREFIX"""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); T0, T1 = float(sys.argv[3]), float(sys.argv[4]); pre = sys.argv[5]
MARK = ['ModJarInspector.extractBlockstatePropertiesRec', 'ModJarInspector.inspect', 'WebMods.runJavaModsBatch', 'WebMods.activateEnabledMods',
        'PackRepository.reload', 'FontManager.finalizeProviderLoading', 'FontManager', 'BlockStateModelLoader', 'SpriteLoader', 'SpriteSourceList',
        'ModelManager', 'listResources', 'SimpleReloadInstance', 'Minecraft.<init>']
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
def nmof(i):
    f = nodes[i]['callFrame']['functionName']; m = re.match(r'wasm-function\[(\d+)\]', f)
    return nm.get(o2i.get(int(m.group(1))), '') if m else ''
ph = {}
def phase(s):
    if s in ph: return ph[s]
    names = []; j = s
    while j is not None: names.append(nmof(j)); j = parent.get(j)
    r = 'other'
    for mk in MARK:
        if any(mk in x for x in names): r = mk; break
    ph[s] = r; return r
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
B = collections.defaultdict(collections.Counter); TOT = collections.Counter()
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    p = phase(s); B[int(ts[k])][p] += dur[k]; TOT[p] += dur[k]
for sec in sorted(B): print('%5.0f s  ' % sec + ', '.join('%s %.0f' % (a, b) for a, b in B[sec].most_common(3)))
print('-- totals'); [print('%8.0f  %s' % (b, a)) for a, b in TOT.most_common()]
