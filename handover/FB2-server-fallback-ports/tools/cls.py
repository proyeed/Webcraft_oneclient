"""FB1: minimal class-file reader: @Mixin targets and handler annotations (type, method selectors, at targets)."""
import struct


def parse(b):
    p = 10
    n = struct.unpack('>H', b[8:10])[0]
    cp = [None] * n
    i = 1
    while i < n:
        t = b[p]
        if t == 1:
            ln = struct.unpack('>H', b[p + 1:p + 3])[0]
            cp[i] = b[p + 3:p + 3 + ln].decode('utf-8', 'replace'); p += 3 + ln
        elif t in (3, 4):
            cp[i] = struct.unpack('>i', b[p + 1:p + 5])[0] if t == 3 else 0; p += 5
        elif t in (5, 6):
            p += 9; i += 1
        elif t in (7, 8, 16, 19, 20):
            cp[i] = ('ref', struct.unpack('>H', b[p + 1:p + 3])[0]); p += 3
        elif t in (9, 10, 11, 12, 17, 18):
            p += 5
        elif t == 15:
            p += 4
        else:
            raise ValueError('cp tag %d' % t)
        i += 1
    def u2():
        nonlocal p
        v = struct.unpack('>H', b[p:p + 2])[0]; p += 2; return v
    def u4():
        nonlocal p
        v = struct.unpack('>I', b[p:p + 4])[0]; p += 4; return v
    p += 2
    this = cp[cp[u2()][1]]
    p += 2
    ni = u2(); p += 2 * ni
    def elem():
        nonlocal p
        tag = chr(b[p]); p += 1
        if tag in 'BCDFIJSZs':
            v = u2(); return cp[v] if tag == 's' else v
        if tag == 'e':
            u2(); return cp[u2()]
        if tag == 'c':
            return cp[u2()]
        if tag == '@':
            return ann()
        if tag == '[':
            return [elem() for _ in range(u2())]
        raise ValueError(tag)
    def ann():
        t = cp[u2()]
        vals = {}
        for _ in range(u2()):
            k = cp[u2()]; vals[k] = elem()
        return (t, vals)
    def attrs():
        nonlocal p
        out = []
        for _ in range(u2()):
            name = cp[u2()]; ln = u4(); end = p + ln
            if name in ('RuntimeInvisibleAnnotations', 'RuntimeVisibleAnnotations'):
                out += [ann() for _ in range(u2())]
            p = end
        return out
    for _ in range(u2()):
        p += 6; attrs()
    methods = []
    for _ in range(u2()):
        p += 2; mn = cp[u2()]; md = cp[u2()]
        methods.append((mn, md, attrs()))
    cattrs = attrs()
    return this, cattrs, methods


def mixin_targets(cattrs):
    out = []
    for t, v in cattrs:
        if t == 'Lorg/spongepowered/asm/mixin/Mixin;':
            for c in v.get('value', []):
                out.append(c[1:-1])
            for s in v.get('targets', []):
                out.append(s.replace('.', '/'))
    return out


def selectors(a, into=None):
    """All 'method' strings in an annotation, nested ones too (MixinExtras wraps)."""
    into = [] if into is None else into
    t, v = a
    for k, x in v.items():
        for item in (x if isinstance(x, list) else [x]):
            if isinstance(item, tuple) and len(item) == 2 and isinstance(item[1], dict):
                selectors(item, into)
            elif k == 'method' and isinstance(item, str):
                into.append(item)
    return into
