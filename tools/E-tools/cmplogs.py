"""E7: compare two harness console logs: left-out summary, left-out mixin names, NPE lines (time stripped)."""
import re, sys
from collections import Counter


def read(p):
    lines = open(p, encoding='utf-8', errors='replace').read().splitlines()
    body = [re.sub(r'^\s*[\d.]+\s+', '', l) for l in lines]
    summ = [l for l in body if 'mixins left out' in l]
    left = sorted({m.group(1) for l in body for m in [re.search(r'Mixin (\S+) left out', l)] if m})
    npe = Counter(re.sub(r'\d+', 'N', l)[:220] for l in body if 'NullPointerException' in l)
    return summ, left, npe


a, b = read(sys.argv[1]), read(sys.argv[2])
print('A summary:', a[0][:1]); print('B summary:', b[0][:1])
print('left-out names A', len(a[1]), 'B', len(b[1]))
print('  only in A:', [x for x in a[1] if x not in b[1]])
print('  only in B:', [x for x in b[1] if x not in a[1]])
print('NPE lines A', sum(a[2].values()), 'B', sum(b[2].values()))
for k in b[2]:
    if k not in a[2]: print('  NEW NPE in B:', b[2][k], k)
