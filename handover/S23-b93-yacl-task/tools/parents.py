import sys, json, collections
P = json.load(open(sys.argv[1])); target = sys.argv[2]
nodes = {n['id']: n for n in P['nodes']}; parent = {}
for n in P['nodes']:
    for c in n.get('children', []): parent[c] = n['id']
def key(n):
    cf = n['callFrame']; return '%s @s%s:%d:%d' % (cf['functionName'] or '(anon)', cf['scriptId'], cf['lineNumber'], cf['columnNumber'])
cnt = collections.Counter(); hits = collections.Counter()
for s in P['samples']: hits[s] += 1
# inclusive samples per node
inc = collections.Counter()
for nid, h in hits.items():
    j = nid
    while j is not None: inc[j] += h; j = parent.get(j)
iv = (P['endTime'] - P['startTime']) / len(P['samples']) / 1000
par = collections.Counter(); gp = collections.Counter(); tot = 0
for nid, n in nodes.items():
    if target in key(n):
        tot += inc[nid]; p = parent.get(nid)
        par[key(nodes[p])] += inc[nid]
        if p is not None and parent.get(p) is not None: gp[key(nodes[parent[p]]) + '  >  ' + key(nodes[p])] += inc[nid]
print('inclusive %s: %.0f ms' % (target, tot * iv))
for k, v in par.most_common(8): print('  parent %8.0f ms  %s' % (v * iv, k))
for k, v in gp.most_common(8): print('  gparent %8.0f ms  %s' % (v * iv, k))
