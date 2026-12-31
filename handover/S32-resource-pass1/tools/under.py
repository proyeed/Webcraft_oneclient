"""S32: for samples in a window whose stack contains a frame matching ROOT (regex on the named frame),
print group split and top self frames (named). Also callers of a frame (CALLERS=regex) when given.
usage: under.py PROFILE OFFSET_S T0 T1 PREFIX ROOT_REGEX [N] [--callers]"""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2]); T0, T1 = float(sys.argv[3]), float(sys.argv[4]); pre = sys.argv[5]
ROOT = re.compile(sys.argv[6]); N = int(sys.argv[7]) if len(sys.argv) > 7 else 40; CALLERS = '--callers' in sys.argv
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
    cf = nodes[i]['callFrame']; f = cf['functionName'] or '(anon)'; u = (cf.get('url') or '').rsplit('/', 1)[-1][:20]
    m = re.match(r'wasm-function\[(\d+)\]', f)
    if m: k = 'wasm[%s] %s' % (m.group(1), nm.get(o2i.get(int(m.group(1))), '?'))
    else: k = '%s @%s:%d:%d' % (f, u or 's' + str(cf['scriptId']), cf['lineNumber'], cf['columnNumber'])
    kc[i] = k; return k
def grp(i):
    cf = nodes[i]['callFrame']; f = cf['functionName']; sid = str(cf['scriptId'])
    if f == '(garbage collector)': return 'GC'
    if f.startswith('wasm-function'):
        k = key(i)
        if '.web.' in k or 'org.teavm' in k or 'java.' in k or k.endswith(' ?'): return 'wasm: webcraft/teavm/jdk (' + ('web' if '.web.' in k else 'teavm' if 'teavm' in k else 'jdk' if 'java.' in k else '?') + ')'
        return 'wasm: game/lib code'
    if f.startswith('jvm__') or (cf['lineNumber'] == 2 and sid not in ('19', '20')): return 'compiled mod code (jvm__)'
    if sid == '19': return 'translator runtime (s19)'
    if sid == '20': return 'bridge (s20)'
    if 'wasm' in f and ('to-js' in f or 'js-to' in f): return 'wasm<->js boundary'
    return 'other'
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
G = collections.Counter(); SELF = collections.Counter(); tot = 0; CAL = collections.Counter(); INC = collections.Counter()
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    ch = []; j = s
    while j is not None: ch.append(j); j = parent.get(j)
    hit = [x for x in ch if ROOT.search(key(x))]
    if not hit: continue
    tot += dur[k]; G[grp(s)] += dur[k]; SELF[key(s)] += dur[k]
    seen = set()
    for x in ch[:ch.index(hit[-1])]:
        kk = key(x)
        if kk not in seen: seen.add(kk); INC[kk] += dur[k]
    if CALLERS:
        h = hit[0]; pi = parent.get(h); CAL[key(pi) if pi else '-'] += dur[k]
print('under /%s/: %.0f ms' % (sys.argv[6], tot))
for g, v in G.most_common(): print('%8.0f ms %5.1f%%  %s' % (v, 100 * v / max(tot, 1), g))
print('-- self'); [print('%8.0f  %s' % (v, x)) for x, v in SELF.most_common(N)]
print('-- inclusive (below root)'); [print('%8.0f  %s' % (v, x)) for x, v in INC.most_common(N)]
if CALLERS: print('-- callers'); [print('%8.0f  %s' % (v, x)) for x, v in CAL.most_common(15)]
