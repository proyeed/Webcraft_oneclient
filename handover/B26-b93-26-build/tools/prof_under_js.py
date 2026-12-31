"""S18: under a Java method (substring of its D1 name), self and inclusive time by JS/wasm function, with scriptId:line:col.
usage: prof_under_js.py <profile> <dump.json> <from_s> <to_s> <java-substring> [N]"""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); ln = json.load(open(sys.argv[2], encoding='utf-8'))['ln']
a = float(sys.argv[3]) * 1e6; b = float(sys.argv[4]) * 1e6; focus = sys.argv[5]; N = int(sys.argv[6]) if len(sys.argv) > 6 else 40
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def nm(i):
    cf = nodes[i]['callFrame']; f = cf.get('functionName') or '(anon)'
    if f.startswith('jvm__'): return 'J:' + ln.get(f, '?')[:120]
    return '%s@%s:%d:%d' % (f[:50], cf.get('scriptId'), cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
cache = {}
def chain(sid):
    if sid in cache: return cache[sid]
    ch = []; cur = sid
    while cur is not None: ch.append(nm(cur)); cur = parent.get(cur)
    cache[sid] = ch; return ch
t = 0; W = 0.0; selfc = collections.Counter(); inc = collections.Counter()
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    ch = chain(sid)
    k = next((j for j, c in enumerate(ch) if c.startswith('J:') and focus in c), None)
    if k is None: continue
    W += dt; selfc[ch[0]] += dt
    for c in set(ch[:k]):
        if not c.startswith('J:'): inc[c] += dt
print('focus %s: %.0f ms' % (focus, W))
print('== self'); [print('%8.0f %s' % (v, k)) for k, v in selfc.most_common(N)]
print('== inclusive JS/wasm (below focus)'); [print('%8.0f %s' % (v, k)) for k, v in inc.most_common(N)]
