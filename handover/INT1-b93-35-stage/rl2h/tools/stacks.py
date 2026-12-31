import sys, json, collections, re
exec(open('tools/paths.py',encoding='utf-8-sig').read().split('EDGE = collections')[0].replace('P = json.load','P = json.load',1))
c = collections.Counter(); ex = {}
for k, s in enumerate(S):
    if not (T0 <= ts[k] < T1): continue
    ch = []; j = s
    while j is not None: ch.append(j); j = parent.get(j)
    ks = [key(x) for x in ch]
    if not any(ROOT.search(x) for x in ks): continue
    # compress: from leaf up, keep first 25 frames, drop '?'
    p = tuple(x for x in ks if not x.startswith('W:?'))[:22]
    c[p] += dur[k]
for p, v in c.most_common(N):
    print('%.0f ms' % v); [print('    ' + x) for x in p]

