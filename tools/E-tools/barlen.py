"""barlen.py <png>...: length of the OneClient loading bar (blue pixels on rows 390-396 between x=320 and 680) as a percentage."""
import sys, zlib, struct
def load(p):
    b = open(p, 'rb').read(); pos = 8; w = h = 0; idat = b''
    while pos < len(b):
        l, t = struct.unpack('>I4s', b[pos:pos + 8]); d = b[pos + 8:pos + 8 + l]; pos += 12 + l
        if t == b'IHDR': w, h, bd, ct = struct.unpack('>IIBB', d[:10])
        elif t == b'IDAT': idat += d
    raw = zlib.decompress(idat); bpp = 4 if ct == 6 else 3; st = w * bpp; rows = []; prev = bytearray(st); i = 0
    for y in range(h):
        f = raw[i]; line = bytearray(raw[i + 1:i + 1 + st]); i += 1 + st
        for x in range(st):
            a = line[x - bpp] if x >= bpp else 0; c = prev[x - bpp] if x >= bpp else 0; up = prev[x]
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + up) & 255
            elif f == 3: line[x] = (line[x] + (a + up) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(up - c), abs(a - c), abs(a + up - 2 * c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else up if pb <= pc else c)) & 255
        rows.append(line); prev = line
    return rows, bpp
for p in sys.argv[1:]:
    rows, bpp = load(p); best = 0
    for y in range(388, 398):
        r = rows[y]; n = 0
        for x in range(320, 680):
            R, G, B = r[x * bpp], r[x * bpp + 1], r[x * bpp + 2]
            if B > 150 and R < 120: n = x
        best = max(best, n)
    print('%s bar %.0f%%' % (p.split('\\')[-1], 100.0 * max(0, best - 320) / 360))
