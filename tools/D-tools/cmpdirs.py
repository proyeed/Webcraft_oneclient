import os, sys, hashlib
a, b = sys.argv[1], sys.argv[2]
fa = {f: os.path.join(dp, f)[len(a) + 1:] for dp, _, fs in os.walk(a) for f in fs}
ra = {os.path.relpath(os.path.join(dp, f), a) for dp, _, fs in os.walk(a) for f in fs}
rb = {os.path.relpath(os.path.join(dp, f), b) for dp, _, fs in os.walk(b) for f in fs}
for r in sorted(ra | rb):
    if r not in ra or r not in rb: print('ONLY', 'b' if r in rb else 'a', r); continue
    x = open(os.path.join(a, r), 'rb').read(); y = open(os.path.join(b, r), 'rb').read()
    print('same' if x == y else 'DIFF', r, len(x), len(y))
