"""Compares two SdfDump files glyph by glyph: box (w, h, xoff, yoff) and every SDF byte.
Usage: python cmp.py a.bin b.bin [--list]"""
import struct, sys

def read(p):
    d = open(p, 'rb').read()
    o, g = 0, {}
    while o < len(d):
        f, cp, w, h, x, y = struct.unpack_from('>6i', d, o); o += 24
        px = d[o:o + w * h]; o += w * h
        g[(f, cp)] = (w, h, x, y, px)
    return g

a, b = read(sys.argv[1]), read(sys.argv[2])
assert a.keys() == b.keys(), 'different glyph lists'
box_diff = same = 0
px_total = px_diff = 0
maxd = 0
hist = {}
worst = []
for k in sorted(a):
    wa, ha, xa, ya, pa = a[k]; wb, hb, xb, yb, pb = b[k]
    if (wa, ha, xa, ya) != (wb, hb, xb, yb):
        box_diff += 1; worst.append((k, 'box', (wa, ha, xa, ya), (wb, hb, xb, yb))); continue
    n = sum(1 for i in range(len(pa)) if pa[i] != pb[i])
    px_total += len(pa); px_diff += n
    if n == 0: same += 1
    else:
        m = max(abs(pa[i] - pb[i]) for i in range(len(pa)))
        maxd = max(maxd, m)
        worst.append((k, n, m))
    for i in range(len(pa)):
        if pa[i] != pb[i]:
            dd = abs(pa[i] - pb[i]); hist[dd] = hist.get(dd, 0) + 1
print(f'glyphs {len(a)}: byte-identical {same}, box differs {box_diff}, pixels compared {px_total}, pixels differ {px_diff}, max byte diff {maxd}')
print('diff histogram (|d|: count):', dict(sorted(hist.items())[:12]), '...' if len(hist) > 12 else '')
if '--list' in sys.argv:
    for w in sorted(worst, key=lambda t: -(t[1] if isinstance(t[1], int) else 1e9))[:25]: print(' ', w)
