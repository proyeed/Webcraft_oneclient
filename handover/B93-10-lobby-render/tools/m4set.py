"""m4set.py JAR... : classes calling org/joml/Matrix4f.set(Lorg/joml/Matrix4fc;)Lorg/joml/Matrix4f; (constant pool scan)."""
import zipfile, io, os, sys, struct
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'

def cp_has_m4set(b):
    # walk the constant pool, collect utf8 and look for a Methodref Matrix4f.set (Matrix4fc)Matrix4f
    try:
        n = struct.unpack('>H', b[8:10])[0]; p = 10; utf = {}; cls = {}; nat = {}; refs = []
        i = 1
        while i < n:
            t = b[p]
            if t == 1:
                l = struct.unpack('>H', b[p+1:p+3])[0]; utf[i] = b[p+3:p+3+l].decode('utf-8', 'replace'); p += 3 + l
            elif t in (3, 4): p += 5
            elif t in (5, 6): p += 9; i += 1
            elif t == 7: cls[i] = struct.unpack('>H', b[p+1:p+3])[0]; p += 3
            elif t == 8: p += 3
            elif t in (9, 10, 11): refs.append(struct.unpack('>HH', b[p+1:p+5])); p += 5
            elif t == 12: nat[i] = struct.unpack('>HH', b[p+1:p+5]); p += 5
            elif t == 15: p += 4
            elif t == 16: p += 3
            elif t in (17, 18): p += 5
            elif t in (19, 20): p += 3
            else: return False
            i += 1
        for c, nt in refs:
            if utf.get(cls.get(c)) == 'org/joml/Matrix4f' and nt in nat:
                nm, ds = nat[nt]
                if utf.get(nm) == 'set' and utf.get(ds) == '(Lorg/joml/Matrix4fc;)Lorg/joml/Matrix4f;':
                    return True
    except Exception:
        return False
    return False

def scan(z, pre):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), pre + n + '!/')
            except Exception: pass
        elif n.endswith('.class'):
            b = z.read(n)
            if b'Matrix4fc' in b and cp_has_m4set(b): print(pre + n)

for a in sys.argv[1:]:
    if os.path.isdir(a):
        for root, _, fs in os.walk(a):
            for f in fs:
                if f.endswith('.class'):
                    b = open(os.path.join(root, f), 'rb').read()
                    if b'Matrix4fc' in b and cp_has_m4set(b): print(os.path.join(root, f)[len(a):])
    else:
        scan(zipfile.ZipFile(os.path.join(D, a)), a + '!/')
