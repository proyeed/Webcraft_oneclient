"""For each surface mismatch terrain_surface.py finds, look at the blocks above it in both saves and say whether a
feature sits there (trunk, plant, snow layer, ...) in either save. Feature placement differs run to run in Webcraft
(see HW HANDOVER), and features turn grass into dirt under trunks and place sand/gravel/clay disks.
Usage: python surface_why.py <saveA> <saveB>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain
from terrain_surface import SURFACE  # noqa: E402  (re-runs the compare on import; cheap enough)
from terrain_shape import FEATURE  # noqa: E402
A, B = terrain.load(sys.argv[1]), terrain.load(sys.argv[2])
def at(S, k, y, i):
    sec = S[k]['blocks'].get(y >> 4)
    return 'minecraft:air' if sec is None else sec[((y & 15) << 8) | i].split('[')[0]
why = collections.Counter(); examples = []
for k in sorted(set(A) & set(B)):
    for sy in set(A[k]['blocks']) | set(B[k]['blocks']):
        xa = A[k]['blocks'].get(sy, ['minecraft:air'] * 4096); xb = B[k]['blocks'].get(sy, ['minecraft:air'] * 4096)
        for i in range(4096):
            na, nb = xa[i].split('[')[0], xb[i].split('[')[0]
            if na == nb or na not in SURFACE or nb not in SURFACE: continue
            y = sy * 16 + (i >> 8); col = i & 255
            above = [(at(A, k, y + d, col), at(B, k, y + d, col)) for d in (1, 2)]
            feat = any(any(f in n for f in FEATURE) or 'melon' in n or 'cocoa' in n for p in above for n in p)
            diff_above = any(p[0] != p[1] for p in above)
            key = 'feature above in a save' if feat else ('blocks above differ' if diff_above else 'same column above')
            why[(key, na[10:], nb[10:])] += 1
            if key == 'same column above' and len(examples) < 12: examples.append((k, y, (col & 15, col >> 4), na, nb, above))
for k, n in why.most_common(): print(n, k)
print('mismatches with nothing different above them:')
for e in examples: print('  ', e)
