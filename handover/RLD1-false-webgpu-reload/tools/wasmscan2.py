import sys, re, collections
sys.argv = [sys.argv[0], '__none__']
exec(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\tools\wasmscan.py').read())
mods = collections.Counter(m for m, f in imports)
print(mods.most_common(20))
for i, (m, f) in enumerate(imports[:15]): print(i, m, f)
for sid, q, size in secs:
    if sid == 0: print('custom', name(q)[0], size)
# exports
ex = [s for s in secs if s[0] == 7][0]; n, r = leb(ex[1]); exps = []
for _ in range(n):
    nm, r = name(r); k = d[r]; r += 1; idx, r = leb(r); exps.append((nm, k, idx))
print('exports', len(exps), [e for e in exps if 'rame' in e[0] or 'main' in e[0].lower()][:30])
