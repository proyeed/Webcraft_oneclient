import sys, json, collections, re
src = open('tools/paths.py', encoding='utf-8-sig').read().split('EDGE = collections')[0]
exec(src)
per = collections.Counter(); callers = collections.Counter()
for k, s in enumerate(S):
    ch = []; j = s
    while j is not None: ch.append(j); j = parent.get(j)
    ks = [key(x) for x in ch]
    idx = [i for i, x in enumerate(ks) if ROOT.search(x)]
    if not idx: continue
    sec = int(ts[k]); per[sec] += dur[k]
    up = [x for x in ks[idx[-1]+1:] if x.startswith('W:') and not x.startswith('W:?')][:4]
    callers[(sec//5*5, tuple(up))] += dur[k]
for s in sorted(per): print(s, round(per[s]))
for (s, u), v in sorted(callers.items()):
    if v > 50: print(s, round(v), ' < '.join(u))
