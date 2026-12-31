"""S17: like prof_s17.py, with jvm__N names from a dump-diag.json (Ln map). Main-thread samples only (stepTrip/Ol excluded).
usage: prof_named.py <profile> <dump.json> <from_s> <to_s> [focus|-] [N]
Prints: self by fn; inclusive time by Java method (each method counted once per sample); focus: nearest 4 Java callers."""
import json, sys, collections, re
p = json.load(open(sys.argv[1], encoding='utf-8')); ln = json.load(open(sys.argv[2], encoding='utf-8'))['ln']
a = float(sys.argv[3]) * 1e6; b = float(sys.argv[4]) * 1e6; focus = sys.argv[5] if len(sys.argv) > 5 and sys.argv[5] != '-' else None
N = int(sys.argv[6]) if len(sys.argv) > 6 else 40
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def nm(i):
    cf = nodes[i]['callFrame']; f = cf.get('functionName') or '(anon)'
    if f.startswith('jvm__'): return f + '=' + ln.get(f, '?')[:150]
    return '%s:%d:%d' % (f[:60], cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
cache = {}
def chain(sid):
    if sid in cache: return cache[sid]
    ch = []; cur = sid
    while cur is not None: ch.append(nm(cur)); cur = parent.get(cur)
    cache[sid] = ch; return ch
t = 0; W = bg = 0.0; selfc = collections.Counter(); inc = collections.Counter(); fo = collections.Counter(); ft = 0.0
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    ch = chain(sid)
    if any(c.startswith('stepTrip:') or c.startswith('Ol:') for c in ch): bg += dt; continue
    W += dt; selfc[ch[0]] += dt
    for c in set(x for x in ch if x.startswith('jvm__')): inc[c.split('=', 1)[1]] += dt
    if focus:
        k = next((j for j, c in enumerate(ch) if c.startswith(focus)), None)
        if k is None: continue
        ft += dt; fo[' < '.join([c.split('=', 1)[1] for c in ch[k:] if c.startswith('jvm__')][:4])] += dt
print('window main ms %.0f, background-stepping ms %.0f' % (W, bg))
print('== self'); [print('%8.0f %s' % (v, k)) for k, v in selfc.most_common(N)]
print('== inclusive by Java method'); [print('%8.0f %s' % (v, k)) for k, v in inc.most_common(N)]
if focus: print('== focus %s %.0f ms, nearest Java callers' % (focus, ft)); [print('%8.0f %s' % (v, k)) for k, v in fo.most_common(20)]
