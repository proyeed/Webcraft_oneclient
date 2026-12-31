"""methods.py <jar> <class-entry>: list methods (name+descriptor, access) of one class file, pure Python."""
import sys, zipfile, struct
z = zipfile.ZipFile(sys.argv[1]); b = z.read(sys.argv[2])
p = 10; n = struct.unpack('>H', b[8:10])[0]; cp = [None] * n; i = 1
while i < n:
    t = b[p]
    if t == 1:
        l = struct.unpack('>H', b[p+1:p+3])[0]; cp[i] = b[p+3:p+3+l].decode('utf-8', 'replace'); p += 3 + l
    elif t in (3, 4): p += 5
    elif t in (5, 6): p += 9; i += 1
    elif t in (7, 8, 16, 19, 20): p += 3
    elif t == 15: p += 4
    else: p += 5
    i += 1
acc, this, sup = struct.unpack('>HHH', b[p:p+6]); p += 6
ni = struct.unpack('>H', b[p:p+2])[0]; p += 2 + 2 * ni
def members(p):
    c = struct.unpack('>H', b[p:p+2])[0]; p += 2; out = []
    for _ in range(c):
        a, nm, ds, ac = struct.unpack('>HHHH', b[p:p+8]); p += 8
        for _ in range(ac):
            l = struct.unpack('>I', b[p+2:p+6])[0]; p += 6 + l
        out.append((a, cp[nm], cp[ds]))
    return p, out
p, fields = members(p); p, meths = members(p)
for a, nm, ds in meths: print(hex(a), nm + ds)
