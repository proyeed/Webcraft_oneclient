"""E7: warning/error lines in log B (normalized) that log A does not have. Handles both log formats (time prefix / CONSOLE prefix)."""
import re, sys
from collections import Counter


def norm(l):
    l = re.sub(r'^\s*[\d.]+\s+', '', l)
    l = re.sub(r'^CONSOLE\s+', '', l)
    return re.sub(r'\d+', 'N', l)[:240]


def read(p):
    return Counter(norm(l) for l in open(p, encoding='utf-8', errors='replace') if re.search(r'\b(error|warning)\b', l[:40]) and 'fakeMethod' not in l)


a, b = read(sys.argv[1]), read(sys.argv[2])
flt = sys.argv[3] if len(sys.argv) > 3 else ''
for k, n in b.most_common():
    if k not in a and re.search(flt, k, re.I): print(n, k)
