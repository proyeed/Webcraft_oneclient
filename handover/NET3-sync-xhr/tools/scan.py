"""NET3: find every call site in JJ's 140 mod jars (nested jars included) that reaches recipe 700's code:
URL.openConnection / URL.openStream / URLConnection.* / HttpURLConnection.* (and javax.net.ssl.HttpsURLConnection).
Prints one line per (jar, class, method, called member). usage: python scan.py > ..\\work\\scan.txt"""
import zipfile, io, struct, sys, os, glob
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
OWNERS = {'java/net/URL', 'java/net/URLConnection', 'java/net/HttpURLConnection', 'javax/net/ssl/HttpsURLConnection'}
# opcode -> operand length (fixed); -1 = special
L = [0]*256
for op in range(0x10, 0x12): L[op] = 1 if op == 0x10 else 2
L[0x12] = 1; L[0x13] = 2; L[0x14] = 2
for op in range(0x15, 0x1a): L[op] = 1
for op in range(0x36, 0x3b): L[op] = 1
L[0x84] = 2
for op in range(0x99, 0xa9): L[op] = 2
L[0xa9] = 1; L[0xaa] = -1; L[0xab] = -1
for op in range(0xb2, 0xb9): L[op] = 2
L[0xb9] = 4; L[0xba] = 4; L[0xbb] = 2; L[0xbc] = 1; L[0xbd] = 2; L[0xc0] = 2; L[0xc1] = 2
L[0xc4] = -1; L[0xc5] = 3; L[0xc6] = 2; L[0xc7] = 2; L[0xc8] = 4; L[0xc9] = 4

def parse(data):
    if data[:4] != b'\xca\xfe\xba\xbe': return None
    n = struct.unpack('>H', data[8:10])[0]; p = 10; cp = [None]*n; i = 1
    while i < n:
        t = data[p]
        if t == 1:
            ln = struct.unpack('>H', data[p+1:p+3])[0]; cp[i] = ('u', data[p+3:p+3+ln].decode('utf-8', 'replace')); p += 3+ln
        elif t in (3, 4): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t == 7 or t == 8 or t == 16 or t == 19 or t == 20: cp[i] = (t, struct.unpack('>H', data[p+1:p+3])[0]); p += 3
        elif t in (9, 10, 11, 12, 17, 18): cp[i] = (t,) + struct.unpack('>HH', data[p+1:p+5]); p += 5
        elif t == 15: p += 4
        else: raise ValueError('cp tag %d' % t)
        i += 1
    u = lambda k: cp[k][1]
    def ref(k):
        e = cp[k]
        if not e or e[0] not in (10, 11): return None
        cls = u(cp[e[1]][1]); nt = cp[e[2]]; return cls, u(nt[1]), u(nt[2])
    p += 6; ic = struct.unpack('>H', data[p:p+2])[0]; p += 2 + 2*ic
    this = None
    def skip_members(p, want):
        cnt = struct.unpack('>H', data[p:p+2])[0]; p += 2; out = []
        for _ in range(cnt):
            _, ni, di, ac = struct.unpack('>HHHH', data[p:p+8]); p += 8
            for _ in range(ac):
                an, al = struct.unpack('>HI', data[p:p+6])
                if want and u(an) == 'Code': out.append((u(ni) + u(di), data[p+6:p+6+al]))
                p += 6+al
        return p, out
    p, _ = skip_members(p, False)
    p, methods = skip_members(p, True)
    hits = []
    for name, code in methods:
        clen = struct.unpack('>I', code[4:8])[0]; c = code[8:8+clen]; q = 0
        while q < len(c):
            op = c[q]
            if op in (0xb6, 0xb7, 0xb8, 0xb9):
                r = ref(struct.unpack('>H', c[q+1:q+3])[0])
                if r and r[0] in OWNERS: hits.append((name, r[0].split('/')[-1] + '.' + r[1] + r[2]))
            ln = L[op]
            if ln >= 0: q += 1 + ln
            elif op == 0xaa:
                q2 = (q + 4) & ~3; lo, hi = struct.unpack('>ii', c[q2+4:q2+12]); q = q2 + 12 + 4*(hi-lo+1)
            elif op == 0xab:
                q2 = (q + 4) & ~3; np_ = struct.unpack('>i', c[q2+4:q2+8])[0]; q = q2 + 8 + 8*np_
            elif op == 0xc4: q += 6 if c[q+1] == 0x84 else 4
    return hits

def walk(z, label, out):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), label + '!/' + n, out)
            except Exception as e: print('# bad nested', label, n, e, file=sys.stderr)
        elif n.endswith('.class') and not n.startswith('META-INF/versions/'):
            try: h = parse(z.read(n))
            except Exception as e: print('# parse fail', label, n, e, file=sys.stderr); continue
            for m, r in h or []: out.append((label, n[:-6], m, r))

out = []
for j in sorted(glob.glob(os.path.join(MODS, '*.jar'))):
    walk(zipfile.ZipFile(j), os.path.basename(j), out)
seen = set()
for row in out:
    if row in seen: continue
    seen.add(row); print('\t'.join(row))
print('# rows', len(seen), file=sys.stderr)
