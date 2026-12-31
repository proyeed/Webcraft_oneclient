"""NET3: reverse call graph for the network call sites. For each method that calls URL.openConnection/openStream
or (Http)URLConnection getInputStream/getResponseCode, list its callers up to 3 levels inside the same top-level
jar (nested jars included). A lambda body lambda$NAME$N is linked to NAME in the same class (heuristic, marked ~).
Each caller line also lists the threading members it touches (Thread, Executor*, CompletableFuture, coroutines).
usage: python callers.py <jar-name-substring>... > ..\\work\\callers.txt"""
import zipfile, io, struct, os, glob, sys, re, collections
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
NET = {('java/net/URL', 'openConnection'), ('java/net/URL', 'openStream'), ('java/net/URLConnection', 'getInputStream'),
       ('java/net/HttpURLConnection', 'getResponseCode'), ('javax/net/ssl/HttpsURLConnection', 'getResponseCode'),
       ('java/net/HttpURLConnection', 'getInputStream'), ('javax/net/ssl/HttpsURLConnection', 'getInputStream')}
THR = re.compile(r'^(java/lang/Thread|java/util/concurrent/|kotlinx/coroutines/|.*/libs/coroutines/|java/util/Timer)')
L = [0]*256
L[0x10] = 1; L[0x11] = 2; L[0x12] = 1; L[0x13] = 2; L[0x14] = 2
for op in list(range(0x15, 0x1a)) + list(range(0x36, 0x3b)) + [0xa9, 0xbc]: L[op] = 1
for op in list(range(0x99, 0xa9)) + list(range(0xb2, 0xb9)) + [0x84, 0xbb, 0xbd, 0xc0, 0xc1, 0xc6, 0xc7]: L[op] = 2
L[0xb9] = 4; L[0xba] = 4; L[0xc5] = 3; L[0xc8] = 4; L[0xc9] = 4; L[0xaa] = L[0xab] = L[0xc4] = -1

def parse(data):
    n = struct.unpack('>H', data[8:10])[0]; p = 10; cp = [None]*n; i = 1
    while i < n:
        t = data[p]
        if t == 1:
            ln = struct.unpack('>H', data[p+1:p+3])[0]; cp[i] = ('u', data[p+3:p+3+ln].decode('utf-8', 'replace')); p += 3+ln
        elif t in (3, 4): p += 5
        elif t in (5, 6): p += 9; i += 1
        elif t in (7, 8, 16, 19, 20): cp[i] = (t, struct.unpack('>H', data[p+1:p+3])[0]); p += 3
        elif t in (9, 10, 11, 12, 17, 18): cp[i] = (t,) + struct.unpack('>HH', data[p+1:p+5]); p += 5
        elif t == 15: cp[i] = (15, data[p+1], struct.unpack('>H', data[p+2:p+4])[0]); p += 4
        else: raise ValueError(t)
        i += 1
    u = lambda k: cp[k][1]
    def ref(k):
        e = cp[k]
        if not e or e[0] not in (9, 10, 11): return None
        nt = cp[e[2]]; return u(cp[e[1]][1]), u(nt[1]), u(nt[2])
    this = u(cp[struct.unpack('>H', data[p+2:p+4])[0]][1])
    p += 6; ic = struct.unpack('>H', data[p:p+2])[0]; p += 2 + 2*ic
    def members(p, want):
        cnt = struct.unpack('>H', data[p:p+2])[0]; p += 2; out = []
        for _ in range(cnt):
            _, ni, di, ac = struct.unpack('>HHHH', data[p:p+8]); p += 8
            for _ in range(ac):
                an, al = struct.unpack('>HI', data[p:p+6])
                if want and u(an) == 'Code': out.append((u(ni) + u(di), data[p+6:p+6+al]))
                p += 6+al
        return p, out
    p, _ = members(p, False); p, methods = members(p, True)
    res = {}
    for name, code in methods:
        clen = struct.unpack('>I', code[4:8])[0]; c = code[8:8+clen]; q = 0; calls = []
        while q < len(c):
            op = c[q]
            if op in (0xb6, 0xb7, 0xb8, 0xb9, 0xb2, 0xb3):
                r = ref(struct.unpack('>H', c[q+1:q+3])[0])
                if r: calls.append(r)
            ln = L[op]
            if ln >= 0: q += 1 + ln
            elif op == 0xaa:
                q2 = (q + 4) & ~3; lo, hi = struct.unpack('>ii', c[q2+4:q2+12]); q = q2 + 12 + 4*(hi-lo+1)
            elif op == 0xab:
                q2 = (q + 4) & ~3; np_ = struct.unpack('>i', c[q2+4:q2+8])[0]; q = q2 + 8 + 8*np_
            else: q += 6 if c[q+1] == 0x84 else 4
        res[name] = calls
    return this, res

def load(j):
    meth = {}
    def walk(z):
        for n in z.namelist():
            if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))))
            elif n.endswith('.class') and not n.startswith('META-INF/versions/'):
                try: this, ms = parse(z.read(n))
                except Exception: continue
                for m, calls in ms.items(): meth[(this, m)] = calls
    walk(zipfile.ZipFile(j)); return meth

for pat in sys.argv[1:]:
    for j in sorted(glob.glob(os.path.join(MODS, '*' + pat + '*.jar'))):
        meth = load(j); rev = collections.defaultdict(set)
        for (cls, m), calls in meth.items():
            for (o, nm, d) in calls: rev[(o, nm + d)].add((cls, m))
            mm = re.match(r'lambda\$(.+?)\$\d+', m)
            if mm:
                for (c2, m2) in meth:
                    if c2 == cls and m2.startswith(mm.group(1) + '('): rev[(cls, m)].add((c2, m2 + ' ~'))
        sinks = [(k, [x for x in v if (x[0], x[1]) in NET]) for k, v in meth.items()]
        sinks = [(k, s) for k, s in sinks if s]
        print('=== ' + os.path.basename(j))
        for (cls, m), s in sorted(sinks):
            print('SINK %s.%s  [%s]' % (cls, m, ', '.join(sorted({o.split('/')[-1] + '.' + nm for o, nm, d in s}))))
            seen = set(); frontier = [((cls, m), 1)]
            while frontier:
                (c, mm_), lvl = frontier.pop(0)
                for (cc, cm) in sorted(rev.get((c, mm_.replace(' ~', '')), ())):
                    if (cc, cm) in seen or lvl > 3: continue
                    seen.add((cc, cm))
                    thr = sorted({o.split('/')[-1] + '.' + nm for o, nm, d in meth.get((cc, cm.replace(' ~', '')), []) if THR.match(o)})
                    print('  ' + '  '*lvl + '<- %s.%s%s' % (cc, cm[:90], ('   THR: ' + ', '.join(thr)) if thr else ''))
                    frontier.append(((cc, cm), lvl + 1))
