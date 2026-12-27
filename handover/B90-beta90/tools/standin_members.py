import zipfile, struct, sys
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P1-preview\webcraft-awt-standins.jar')
def parse(b):
    p = 10; n = struct.unpack('>H', b[8:10])[0]; cp = [None]*n; i = 1
    while i < n:
        t = b[p]
        if t == 1:
            l = struct.unpack('>H', b[p+1:p+3])[0]; cp[i] = b[p+3:p+3+l].decode('utf8', 'replace'); p += 3+l
        elif t in (7, 8, 16, 19, 20): cp[i] = ('ref', struct.unpack('>H', b[p+1:p+3])[0]); p += 3
        elif t in (3, 4, 9, 10, 11, 12, 17, 18): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t == 15: p += 4
        i += 1
    acc, this, sup = struct.unpack('>HHH', b[p:p+6]); p += 6
    ni = struct.unpack('>H', b[p:p+2])[0]; p += 2 + 2*ni
    def skipattrs(p):
        na = struct.unpack('>H', b[p:p+2])[0]; p += 2
        for _ in range(na): p += 6 + struct.unpack('>I', b[p+2:p+6])[0]
        return p
    nf = struct.unpack('>H', b[p:p+2])[0]; p += 2; fs = []
    for _ in range(nf): a, nm, ds = struct.unpack('>HHH', b[p:p+6]); fs.append(cp[nm]); p = skipattrs(p+6)
    nm_ = struct.unpack('>H', b[p:p+2])[0]; p += 2; ms = []
    for _ in range(nm_): a, nm, ds = struct.unpack('>HHH', b[p:p+6]); ms.append(cp[nm]+cp[ds]); p = skipattrs(p+6)
    supn = cp[cp[sup][1]] if sup else None
    return supn, fs, ms
for c in ['java/awt/Component', 'java/awt/Cursor', 'java/awt/event/KeyEvent', 'java/awt/Toolkit', 'org/lwjgl/stb/STBTruetype', 'org/lwjgl/stb/STBTTFontinfo']:
    s, fs, ms = parse(z.read(c + '.class'))
    print('##', c, 'super', s); print('   fields', fs[:30]); print('   methods', [m for m in ms][:60])
