"""Report whether a screenshot shows Minecraft GUI (dark panels / gray buttons) or only the background world.
Usage: python kiro-gui-check.py <png> [...]"""
import sys, zlib, struct

def read_png(path):
    data = open(path, 'rb').read()
    assert data[:8] == b'\x89PNG\r\n\x1a\n'
    pos, idat, w, h, ct = 8, b'', 0, 0, 0
    while pos < len(data):
        ln, typ = struct.unpack('>I4s', data[pos:pos + 8])
        body = data[pos + 8:pos + 8 + ln]
        if typ == b'IHDR':
            w, h, bd, ct = struct.unpack('>IIBB', body[:10])
        elif typ == b'IDAT':
            idat += body
        pos += 12 + ln
    bpp = {2: 3, 6: 4}[ct]
    raw = zlib.decompress(idat)
    stride = w * bpp
    rows, prev, i = [], bytearray(stride), 0
    for _ in range(h):
        f = raw[i]; i += 1
        line = bytearray(raw[i:i + stride]); i += stride
        for x in range(stride):
            a = line[x - bpp] if x >= bpp else 0
            b = prev[x]; c = prev[x - bpp] if x >= bpp else 0
            if f == 1: line[x] = (line[x] + a) & 255
            elif f == 2: line[x] = (line[x] + b) & 255
            elif f == 3: line[x] = (line[x] + (a + b) // 2) & 255
            elif f == 4:
                p = a + b - c; pa, pb, pc = abs(p - a), abs(p - b), abs(p - c)
                line[x] = (line[x] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        rows.append(line); prev = line
    return w, h, bpp, rows

def verdict(path):
    w, h, bpp, rows = read_png(path)
    sx, sy = w / 1000.0, h / 680.0
    gray = total = 0
    for y in range(int(628 * sy), int(655 * sy), 2):
        r = rows[y]
        for x in list(range(int(160 * sx), int(360 * sx), 2)) + list(range(int(640 * sx), int(840 * sx), 2)):
            R, G, B = r[x * bpp], r[x * bpp + 1], r[x * bpp + 2]
            total += 1
            if abs(R - G) < 8 and abs(G - B) < 8 and 60 < R < 200: gray += 1
    g = gray / total
    return f'{"GUI" if g > 0.6 else "NOGUI"} buttons={g:.2f}'
for p in sys.argv[1:]:
    try: print(p.split('\\')[-1], verdict(p))
    except Exception as e: print(p, 'ERR', e)
