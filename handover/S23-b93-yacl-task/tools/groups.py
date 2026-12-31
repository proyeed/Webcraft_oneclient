"""S21: self time per group (script / kind) and the top translator-runtime functions, per window.
usage: groups.py PROFILE OFFSET_S name=t0:t1 ...   (seconds after Chrome start)"""
import sys, json, collections, re
P = json.load(open(sys.argv[1])); OFF = float(sys.argv[2])
W = [(x.split('=')[0], float(x.split('=')[1].split(':')[0]), float(x.split('=')[1].split(':')[1])) for x in sys.argv[3:]]
nodes = {n['id']: n for n in P['nodes']}
urls = {}
for n in P['nodes']:
    cf = n['callFrame']; urls.setdefault(cf['scriptId'], cf.get('url', ''))
def grp(n):
    cf = n['callFrame']; f = cf['functionName']; sid = str(cf['scriptId'])
    if f in ('(garbage collector)',): return 'GC'
    if f in ('(program)', '(idle)', '(root)'): return f
    if f.startswith('wasm-function') or cf.get('url', '').startswith('wasm'): return 'wasm engine'
    if f.startswith('jvm__') or re.match(r'.*@?\(anon\)', f) and cf['lineNumber'] in (2,) and sid not in ('19', '20'): return 'compiled mod/game code (jvm__ scripts)'
    if sid == '19': return 'translator runtime (s19)'
    if sid == '20': return 'bridge (s20)'
    if sid == '18': return 'engine glue (s18)'
    if 'webcraft-v31' in cf.get('url', ''): return 'page script'
    if f in ('wasm-to-js', 'js-to-wasm:iii:i') or f.startswith('js-to-wasm') or f.startswith('wasm-to-js'): return 'wasm<->js boundary'
    if sid == '0': return 'V8 builtins (%s)' % f
    return 'other scripts'
S, D = P['samples'], P['timeDeltas']; ts = []; t = P['startTime']
for d in D: t += d; ts.append((t - P['startTime']) / 1e6 + OFF)
dur = [(D[k + 1] if k + 1 < len(D) else 0) / 1000.0 for k in range(len(S))]
g = {nid: grp(n) for nid, n in nodes.items()}
for name, w0, w1 in W:
    c = collections.Counter(); tot = 0
    for k, s in enumerate(S):
        if w0 <= ts[k] < w1: c[g[s]] += dur[k]; tot += dur[k]
    print('===== %s %.1f-%.1f s: %.0f ms' % (name, w0, w1, tot))
    for k, v in c.most_common(14): print('%8.0f ms %5.1f%%  %s' % (v, 100 * v / tot, k))
