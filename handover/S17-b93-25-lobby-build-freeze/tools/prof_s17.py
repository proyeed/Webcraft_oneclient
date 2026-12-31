"""S17: window analysis of a .cpuprofile, main-thread only (samples under stepTrip/Ol = background stepping are counted apart).
usage: prof_s17.py <file> <from_s> <to_s> [focus_fn_prefix] [N]
Prints: script urls, self time by function+url, and for focus fn: callers chain (first 12 frames above) totals."""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); a = float(sys.argv[2]) * 1e6; b = float(sys.argv[3]) * 1e6
focus = sys.argv[4] if len(sys.argv) > 4 and sys.argv[4] != '-' else None; N = int(sys.argv[5]) if len(sys.argv) > 5 else 40
nodes = {n['id']: n for n in p['nodes']}; parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
urls = {}
def name(i):
    cf = nodes[i]['callFrame']; u = cf.get('url', '')
    if u not in urls: urls[u] = len(urls)
    return '%s@%d:%d:%d' % ((cf.get('functionName') or '(anon)')[:70], urls[u], cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
t = 0; selfms = collections.Counter(); bg = 0.0; W = 0.0; fc = collections.Counter(); fjvm = collections.Counter(); ftot = 0.0
for i, sid in enumerate(p['samples']):
    t += p['timeDeltas'][i]
    if t < a or t > b: continue
    dt = (p['timeDeltas'][i + 1] if i + 1 < len(p['timeDeltas']) else 0) / 1000.0
    ch = []; cur = sid
    while cur is not None: ch.append(name(cur)); cur = parent.get(cur)
    if any(c.startswith('stepTrip@') or c.startswith('Ol@') for c in ch): bg += dt; continue
    W += dt; selfms[ch[0]] += dt
    if focus:
        k = next((j for j, c in enumerate(ch) if c.startswith(focus)), None)
        if k is None: continue
        ftot += dt; fc[' < '.join(ch[k:k + 14])] += dt
        js = [c for c in ch[k:] if c.startswith('jvm__')][:3]; fjvm[' < '.join(js)] += dt
print('window main ms %.0f, background-stepping ms %.0f' % (W, bg))
print('== urls'); [print(i, u[:150]) for u, i in urls.items()]
print('== self'); [print('%8.0f %s' % (v, k)) for k, v in selfms.most_common(N)]
if focus:
    print('== focus %s total %.0f; callers' % (focus, ftot)); [print('%8.0f %s' % (v, k)) for k, v in fc.most_common(20)]
    print('== nearest jvm callers'); [print('%8.0f %s' % (v, k)) for k, v in fjvm.most_common(25)]
