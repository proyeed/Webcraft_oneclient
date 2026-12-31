"""S16: time inside every call of functions whose name contains PATTERN in a .cpuprofile.
usage: prof_sub.py <file.cpuprofile> <pattern> [N]
Prints: total ms with PATTERN on the stack, self time per function under it, and the direct children of PATTERN by total."""
import json, sys, collections
p = json.load(open(sys.argv[1], encoding='utf-8')); pat = sys.argv[2]; N = int(sys.argv[3]) if len(sys.argv) > 3 else 40
nodes = {n['id']: n for n in p['nodes']}
parent = {}
for n in p['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def name(n):
    cf = n['callFrame']; fn = cf.get('functionName') or '(anonymous)'
    url = cf.get('url', ''); short = url.rsplit('/', 1)[-1][:30]
    return '%s [%s:%s:%s]' % (fn[:110], short, cf.get('lineNumber', -1) + 1, cf.get('columnNumber', -1) + 1)
samples, deltas = p.get('samples', []), p.get('timeDeltas', [])
selfms = collections.Counter(); child = collections.Counter(); tot = 0.0; stacks = collections.Counter()
for i, sid in enumerate(samples):
    dt = (deltas[i + 1] if i + 1 < len(deltas) else 0) / 1000.0
    chain = []; cur = sid
    while cur is not None: chain.append(cur); cur = parent.get(cur)
    hit = [j for j, c in enumerate(chain) if pat in (nodes[c]['callFrame'].get('functionName') or '')]
    if not hit: continue
    top = hit[0]  # innermost PATTERN frame
    tot += dt; selfms[name(nodes[sid])] += dt
    if top > 0: child[name(nodes[chain[top - 1]])] += dt
    else: child['(self)'] += dt
    stacks[' < '.join(name(nodes[c]).split(' [')[0] for c in chain[:min(top + 1, 8)])] += dt
print('%s on stack: %.0f ms' % (pat, tot))
print('== self time under it'); [print('%9.0f  %s' % (v, k)) for k, v in selfms.most_common(N)]
print('== direct children (total)'); [print('%9.0f  %s' % (v, k)) for k, v in child.most_common(N)]
print('== leaf stacks'); [print('%9.0f  %s' % (v, k)) for k, v in stacks.most_common(25)]
