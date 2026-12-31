"""INJ1: inverse of webcraft-b93src scripts/mod_engine/class_pack.py (WCP2 -> zip). usage: wcp_unpack.py IN.wcp OUT.zip"""
import struct, sys, zipfile
WIDTH = {3: 5, 4: 5, 5: 9, 6: 9, 7: 3, 8: 3, 9: 5, 10: 5, 11: 5, 12: 5, 15: 4, 16: 3, 17: 5, 18: 5, 19: 3, 20: 3}
def unpack(b):
    magic, C, N = struct.unpack_from('<4sII', b, 0); assert magic == b'WCP\x02', magic
    p = 12; ents = []; last = b''
    for _ in range(N):
        ps, osz, tsz, nt, nr = struct.unpack_from('<HIIII', b, p); p += 18
        pre = b[p]; p += 1
        path = last[:pre] + b[p:p + ps - 1]; p += ps - 1; last = path
        ents.append((path.decode('utf-8'), osz, tsz, nt, nr))
    d = []
    while len(d) < C:
        if b[p] == 1:
            n = (b[p+1] << 8) | b[p+2]; d.append(b[p:p+3+n]); p += 3 + n
        else:
            pre = b[p] - 1; n = (b[p+1] << 8) | b[p+2]; dist = b[p+3]; suf = b[p+4:p+4+n]; p += 4 + n
            body = d[len(d) - dist][3:3+pre] + suf
            d.append(bytes([1, len(body) >> 8, len(body) & 255]) + body)
    T = sum(e[3] for e in ents); R = sum(e[4] for e in ents)
    tok, lit, tail = p, p + T, p + T + R
    out = []
    for path, osz, tsz, nt, nr in ents:
        if nt == 0 and nr == 0:
            data = b[tail:tail+tsz]
        else:
            ops = b[tok:tok+nt]; raw = b[lit:lit+nr]; oi = 0; ri = 10
            o = bytearray(raw[:10]); count = (raw[8] << 8) | raw[9]; slot = 1
            def leb(buf, i):
                v = 0; s = 0
                while True:
                    c = buf[i]; i += 1; v |= (c & 127) << s; s += 7
                    if c < 128: return v, i
            def ref():
                nonlocal ri
                c = raw[ri]
                if c < 128: ri += 1; idx = slot + c - 64
                else: v, ri = leb(raw, ri); idx = v - 128
                o.extend(bytes([idx >> 8, idx & 255]))
            while slot < count:
                v, oi = leb(ops, oi)
                if v >= 21: o.extend(d[v - 21]); slot += 1; continue
                tag = v; o.append(tag)
                if 3 <= tag <= 6: w = WIDTH[tag] - 1; o.extend(raw[ri:ri+w]); ri += w
                else:
                    if tag in (9, 10, 11, 12): ref()
                    elif tag == 15: o.extend(raw[ri:ri+1]); ri += 1
                    elif tag in (17, 18): o.extend(raw[ri:ri+2]); ri += 2
                    ref()
                slot += 2 if tag in (5, 6) else 1
            assert oi == nt and ri == nr, (path, oi, nt, ri, nr)
            data = bytes(o) + b[tail:tail+tsz]
        assert len(data) == osz, (path, len(data), osz)
        out.append((path, data)); tok += nt; lit += nr; tail += tsz
    return out
if __name__ == '__main__':
    files = unpack(open(sys.argv[1], 'rb').read())
    with zipfile.ZipFile(sys.argv[2], 'w', zipfile.ZIP_STORED) as z:
        for path, data in files: z.writestr(path, data)
    print(sys.argv[2], len(files), 'files')
