"""Histogram of block differences (A -> B) between two dumped saves, for chunks with the same status.
Usage: python terrain_pairs.py <saveA> <saveB>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain
A, B = terrain.load(sys.argv[1]), terrain.load(sys.argv[2])
pairs = collections.Counter(); ys = collections.Counter()
for k in set(A) & set(B):
    if A[k]['status'] != B[k]['status']: continue
    for y in set(A[k]['blocks']) | set(B[k]['blocks']):
        xa = A[k]['blocks'].get(y, ['minecraft:air'] * 4096); xb = B[k]['blocks'].get(y, ['minecraft:air'] * 4096)
        for i in range(4096):
            if xa[i] != xb[i]:
                pairs[(xa[i].split('[')[0], xb[i].split('[')[0])] += 1; ys[(y * 16 + (i >> 8)) // 16 * 16] += 1
for (a, b), n in pairs.most_common(25): print('%7d  %s -> %s' % (n, a, b))
print('by y (section base):', sorted(ys.items()))
