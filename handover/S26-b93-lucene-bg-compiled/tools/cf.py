"""S26: minimal class-file reader (constant pool, methods, code, instruction walk). Read only."""
import struct, zipfile

OPLEN = {}
for o in range(0, 256): OPLEN[o] = 1
for o in (16, 18, 21, 22, 23, 24, 25, 54, 55, 56, 57, 58, 169, 188): OPLEN[o] = 2
for o in (17, 19, 20, 132, 153, 154, 155, 156, 157, 158, 159, 160, 161, 162, 163, 164, 165, 166, 167, 168,
          178, 179, 180, 181, 182, 183, 184, 187, 189, 192, 193, 198, 199): OPLEN[o] = 3
OPLEN[197] = 4; OPLEN[185] = 5; OPLEN[186] = 5; OPLEN[200] = 5; OPLEN[201] = 5


class CF:
    def __init__(s, b):
        s.b = b; p = 8; n = struct.unpack('>H', b[p:p + 2])[0]; p += 2
        cp = [None] * n; i = 1
        while i < n:
            t = b[p]; p += 1
            if t == 1:
                l = struct.unpack('>H', b[p:p + 2])[0]; cp[i] = ('utf', b[p + 2:p + 2 + l].decode('utf-8', 'replace')); p += 2 + l
            elif t in (3, 4): cp[i] = ('num', b[p:p + 4]); p += 4
            elif t in (5, 6): cp[i] = ('num8', b[p:p + 8]); p += 8; i += 1
            elif t == 7: cp[i] = ('cls', struct.unpack('>H', b[p:p + 2])[0]); p += 2
            elif t == 8: cp[i] = ('str', struct.unpack('>H', b[p:p + 2])[0]); p += 2
            elif t in (9, 10, 11): cp[i] = ({9: 'f', 10: 'm', 11: 'im'}[t],) + struct.unpack('>HH', b[p:p + 4]); p += 4
            elif t == 12: cp[i] = ('nt',) + struct.unpack('>HH', b[p:p + 4]); p += 4
            elif t == 15: cp[i] = ('mh', b[p], struct.unpack('>H', b[p + 1:p + 3])[0]); p += 3
            elif t == 16: cp[i] = ('mt', struct.unpack('>H', b[p:p + 2])[0]); p += 2
            elif t in (17, 18): cp[i] = ('indy',) + struct.unpack('>HH', b[p:p + 4]); p += 4
            elif t in (19, 20): cp[i] = ('mod', 0); p += 2
            else: raise ValueError('cp tag %d' % t)
            i += 1
        s.cp = cp
        s.access, ti, si = struct.unpack('>HHH', b[p:p + 6]); p += 6
        s.name = s.cname(ti); s.super = s.cname(si) if si else None
        ni = struct.unpack('>H', b[p:p + 2])[0]; p += 2
        s.ifaces = [s.cname(struct.unpack('>H', b[p + 2 * k:p + 2 * k + 2])[0]) for k in range(ni)]; p += 2 * ni
        nf = struct.unpack('>H', b[p:p + 2])[0]; p += 2
        for _ in range(nf):
            p += 6; na = struct.unpack('>H', b[p:p + 2])[0]; p += 2
            for _ in range(na): l = struct.unpack('>I', b[p + 2:p + 6])[0]; p += 6 + l
        nm = struct.unpack('>H', b[p:p + 2])[0]; p += 2
        s.methods = {}
        for _ in range(nm):
            acc, ni_, di = struct.unpack('>HHH', b[p:p + 6]); p += 6
            na = struct.unpack('>H', b[p:p + 2])[0]; p += 2; code = None
            for _ in range(na):
                an = s.utf(struct.unpack('>H', b[p:p + 2])[0]); l = struct.unpack('>I', b[p + 2:p + 6])[0]
                if an == 'Code':
                    cl = struct.unpack('>I', b[p + 10:p + 14])[0]; code = b[p + 14:p + 14 + cl]
                p += 6 + l
            s.methods[s.utf(ni_) + s.utf(di)] = (acc, code)

    def utf(s, i): return s.cp[i][1]
    def cname(s, i): return s.utf(s.cp[i][1])

    def ref(s, i):
        e = s.cp[i]
        if e[0] in ('f', 'm', 'im'):
            nt = s.cp[e[2]]; return s.cname(e[1]), s.utf(nt[1]), s.utf(nt[2])
        if e[0] == 'cls': return s.cname(i), None, None
        return None

    def insns(s, code):
        p = 0; out = []
        while p < len(code):
            op = code[p]
            if op == 170:
                q = (p + 4) & ~3; lo, hi = struct.unpack('>ii', code[q + 4:q + 12]); ln = q + 12 + 4 * (hi - lo + 1) - p
            elif op == 171:
                q = (p + 4) & ~3; n = struct.unpack('>i', code[q + 4:q + 8])[0]; ln = q + 8 + 8 * n - p
            elif op == 196:
                ln = 6 if code[p + 1] == 132 else 4
            else:
                ln = OPLEN[op]
            idx = struct.unpack('>H', code[p + 1:p + 3])[0] if ln >= 3 and op in (178, 179, 180, 181, 182, 183, 184, 185, 186, 187, 189, 192, 193, 197) else None
            out.append((p, op, idx)); p += ln
        return out


def load_jars(paths, nested=False):
    import io
    C = {}
    zs = [zipfile.ZipFile(jp) for jp in paths]
    k = 0
    while k < len(zs):
        z = zs[k]; k += 1
        names = z.namelist()
        if nested:
            for n in names:
                if n.endswith('.jar'):
                    try: zs.append(zipfile.ZipFile(io.BytesIO(z.read(n))))
                    except Exception: pass
        for n in names:
            if n.endswith('.class') and not n.startswith('META-INF/'):
                try:
                    c = CF(z.read(n))
                except Exception as x:
                    continue
                C.setdefault(c.name, c)
    return C
