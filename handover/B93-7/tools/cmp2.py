"""cmp2.py A B : show every differing region between two text files (difflib on char runs, context 60)."""
import sys, difflib
a = open(sys.argv[1], encoding='utf-8', errors='replace').read()
b = open(sys.argv[2], encoding='utf-8', errors='replace').read()
print('sizes', len(a), len(b))
sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
# fast path: find common prefix/suffix chunks manually to avoid O(n^2) on 16 MB
i = 0; n = 0
import re
pos_a = pos_b = 0
while pos_a < len(a) and pos_b < len(b):
    if a[pos_a] == b[pos_b]:
        # skip equal run quickly
        j = 0
        step = 1 << 16
        while pos_a + step <= len(a) and pos_b + step <= len(b) and a[pos_a:pos_a + step] == b[pos_b:pos_b + step]:
            pos_a += step; pos_b += step
        while pos_a < len(a) and pos_b < len(b) and a[pos_a] == b[pos_b]:
            pos_a += 1; pos_b += 1
        continue
    # find resync: smallest k so that next 40 chars match
    found = None
    for da in range(0, 200):
        for db in range(0, 200):
            if a[pos_a + da:pos_a + da + 40] == b[pos_b + db:pos_b + db + 40]:
                found = (da, db); break
        if found: break
    n += 1
    print('--- diff %d at a=%d b=%d' % (n, pos_a, pos_b))
    print('  A:', a[pos_a - 60:pos_a + (found[0] if found else 100) + 20])
    print('  B:', b[pos_b - 60:pos_b + (found[1] if found else 100) + 20])
    if not found or n > 30: break
    pos_a += found[0]; pos_b += found[1]
print('regions', n)
