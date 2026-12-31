"""NET4: inventory of CompletableFuture.supplyAsync/runAsync call sites in every mod jar (nested jars included,
META-INF/versions/ skipped), with the task target (LambdaMetafactory impl, `new X`, or Kotlin X.INSTANCE), executor
hint, and whether the target can reach a network sink (BFS depth 8 inside the same top-level jar).
Pass-through wrappers (a method whose own supplyAsync/runAsync task is a parameter, target "?", e.g. Resourcify
MultiThreading.supplyAsync) are followed: their callers are listed too, member "... via Wrapper.name".
REACH: a strict BFS first (exact owner+name+desc, superclass chain); only if that finds no sink, a second BFS that
also lets invokevirtual/invokeinterface with no body resolve to same name+desc methods in jar classes that extend or
implement the owner (never java/lang/Object); a sink found only that way is marked [via-iface].
Second section: completeAsync and the *Async callback methods (counts only).
Class-file parsing copied from NET3-sync-xhr/tools/callers.py and extended with invokedynamic + BootstrapMethods.
usage: python scan_cf.py > ..\\work\\scan_cf.txt"""
import zipfile, io, struct, os, glob, sys, collections
MODS = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
CF = 'java/util/concurrent/CompletableFuture'
LMF = 'java/lang/invoke/LambdaMetafactory'
SINK_OWN = {'java/net/URL', 'java/net/URLConnection', 'java/net/HttpURLConnection', 'javax/net/ssl/HttpsURLConnection'}
SINK_NAME = {'openStream', 'getInputStream', 'getResponseCode', 'getResponseMessage', 'getContentLength',
             'getContentLengthLong', 'getContentType', 'getHeaderField'}
MAXD = 8

def sink_kind(o, n):
    if o in SINK_OWN and n in SINK_NAME: return 'net'
    if o == 'java/net/http/HttpClient' and n in ('send', 'sendAsync'): return 'other-net'
    if o.startswith('okhttp3/') and n == 'execute': return 'other-net'
    if o.startswith('org/apache/http') and n == 'execute': return 'other-net'
    if o == 'java/net/Socket' and n in ('<init>', 'connect'): return 'other-net'
    return None

L = [0]*256
L[0x10] = 1; L[0x11] = 2; L[0x12] = 1; L[0x13] = 2; L[0x14] = 2
for op in list(range(0x15, 0x1a)) + list(range(0x36, 0x3b)) + [0xa9, 0xbc]: L[op] = 1
for op in list(range(0x99, 0xa9)) + list(range(0xb2, 0xb9)) + [0x84, 0xbb, 0xbd, 0xc0, 0xc1, 0xc6, 0xc7]: L[op] = 2
L[0xb9] = 4; L[0xba] = 4; L[0xc5] = 3; L[0xc8] = 4; L[0xc9] = 4; L[0xaa] = L[0xab] = L[0xc4] = -1
OPN = {0xb2: 'getstatic', 0xb3: 'putstatic', 0xb4: 'getfield', 0xb5: 'putfield', 0xb6: 'invokevirtual',
       0xb7: 'invokespecial', 0xb8: 'invokestatic', 0xb9: 'invokeinterface', 0xba: 'invokedynamic', 0xbb: 'new',
       0x19: 'aload', 0x2a: 'aload 0', 0x2b: 'aload 1', 0x2c: 'aload 2', 0x2d: 'aload 3', 0x01: 'aconst_null',
       0xc0: 'checkcast'}
KIND = {0xb6: 'v', 0xb7: 'p', 0xb8: 's', 0xb9: 'i', 0xba: 'd'}
EVOPS = (0xb2, 0xb6, 0xb7, 0xb8, 0xb9, 0xba, 0xbb)

def parse(data):
    """returns (this, super, interfaces, {name+desc: (ev, sites, asyncs)})
    ev: ordered list of (op, info) for getstatic/invoke*/invokedynamic(LMF impl or None)/new
    sites: list of (member, name, ev-index, exechint) for CompletableFuture.supplyAsync/runAsync
    asyncs: list of member names for other *Async CompletableFuture/CompletionStage calls"""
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
    def cls(k): return u(cp[k][1])
    this = cls(struct.unpack('>H', data[p+2:p+4])[0])
    si = struct.unpack('>H', data[p+4:p+6])[0]; sup = cls(si) if si else None
    p += 6; ic = struct.unpack('>H', data[p:p+2])[0]
    ifaces = [cls(x) for x in struct.unpack('>%dH' % ic, data[p+2:p+2+2*ic])]; p += 2 + 2*ic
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
    bsms = []  # class attribute BootstrapMethods: (method-handle cp index, [arg cp indexes])
    ac = struct.unpack('>H', data[p:p+2])[0]; p += 2
    for _ in range(ac):
        an, al = struct.unpack('>HI', data[p:p+6])
        if u(an) == 'BootstrapMethods':
            q = p + 6; nb = struct.unpack('>H', data[q:q+2])[0]; q += 2
            for _ in range(nb):
                mref, na = struct.unpack('>HH', data[q:q+4]); q += 4
                bsms.append((mref, list(struct.unpack('>%dH' % na, data[q:q+2*na])))); q += 2*na
        p += 6 + al
    def mh(k):
        e = cp[k]
        return ref(e[2]) if e and e[0] == 15 else None
    def indy_impl(k):
        e = cp[k]
        if not e or e[0] != 18 or e[1] >= len(bsms): return None
        mref, args = bsms[e[1]]; b = mh(mref)
        if not b or b[0] != LMF or len(args) < 2: return None
        return mh(args[1])
    res = {}
    for name, code in methods:
        clen = struct.unpack('>I', code[4:8])[0]; c = code[8:8+clen]; q = 0
        ev = []; sites = []; asyncs = []; prevtext = []
        while q < len(c):
            op = c[q]; text = OPN.get(op, 'op%02x' % op); info = None
            if op in (0xb6, 0xb7, 0xb8, 0xb9, 0xb2, 0xb3, 0xb4, 0xb5):
                info = ref(struct.unpack('>H', c[q+1:q+3])[0])
                if info: text += ' %s.%s' % (info[0], info[1])
            elif op == 0xba:
                info = indy_impl(struct.unpack('>H', c[q+1:q+3])[0])
            elif op == 0xbb:
                info = cls(struct.unpack('>H', c[q+1:q+3])[0]); text += ' ' + info
            elif op == 0x19:
                text += ' %d' % c[q+1]
            if op in (0xb6, 0xb8, 0xb9) and info and info[0] in (CF, 'java/util/concurrent/CompletionStage'):
                o, nm, d = info
                if nm in ('supplyAsync', 'runAsync') and op == 0xb8:
                    ex = 'Executor;)' in d
                    hint = ''
                    if ex:  # instruction just before the call; checkcast is skipped and noted
                        k = len(prevtext) - 1; cc = ''
                        while k >= 0 and prevtext[k] == 'checkcast': k -= 1; cc = ' (checkcast)'
                        hint = (prevtext[k] if k >= 0 else '?') + cc
                    sites.append((nm + (' exec' if ex else ''), nm, len(ev), hint))
                elif nm.endswith('Async') and nm not in ('supplyAsync', 'runAsync'):
                    asyncs.append(nm)
            if op in EVOPS and (info or op == 0xba): ev.append((op, info))
            prevtext.append(text)
            ln = L[op]
            if ln >= 0: q += 1 + ln
            elif op == 0xaa:
                q2 = (q + 4) & ~3; lo, hi = struct.unpack('>ii', c[q2+4:q2+12]); q = q2 + 12 + 4*(hi-lo+1)
            elif op == 0xab:
                q2 = (q + 4) & ~3; np_ = struct.unpack('>i', c[q2+4:q2+8])[0]; q = q2 + 8 + 8*np_
            else: q += 6 if c[q+1] == 0x84 else 4
        res[name] = (ev, sites, asyncs)
    return this, sup, ifaces, res

def find_target(ev, k, nm, stop, meth):
    """nearest preceding LMF invokedynamic / new X / Kotlin X.INSTANCE before ev[k]; stops at a previous call in stop"""
    for j in range(k - 1, -1, -1):
        op, i = ev[j]
        if op == 0xba and i: return '%s.%s%s' % i
        if op == 0xbb: return '%s.%s' % (i, 'get()' if nm == 'supplyAsync' else 'run()')
        if op == 0xb2 and i[1] == 'INSTANCE' and i[2] == 'L%s;' % i[0] and i[0] != ev[k][1][0] \
                and resolve_target(meth, '%s.%s' % (i[0], 'get()' if nm == 'supplyAsync' else 'run()')):
            return '%s.%s' % (i[0], 'get()' if nm == 'supplyAsync' else 'run()')
        if op in (0xb6, 0xb8, 0xb9) and (i[0], i[1] + i[2]) in stop: break
    return '?'

def load(j):
    meth = {}; origin = {}; fails = []; hier = {}
    def walk(z, path):
        for n in z.namelist():
            if n.startswith('META-INF/versions/'): continue
            if n.endswith('.jar'):
                try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), path + '!/' + n)
                except Exception as e: fails.append('%s!/%s: %r' % (path, n, e))
            elif n.endswith('.class'):
                try: this, sup, ifs, ms = parse(z.read(n))
                except Exception as e: fails.append('%s!/%s: %r' % (path, n, e)); continue
                origin[this] = path; hier[this] = (sup, ifs)
                for m, v in ms.items(): meth[(this, m)] = v
    walk(zipfile.ZipFile(j), os.path.basename(j))
    byname = collections.defaultdict(list)
    for (c, m) in meth: byname[m].append(c)
    return meth, origin, fails, byname, hier

def short(c): return c.split('/')[-1]

def ancestors(hier, c, memo):
    if c in memo: return memo[c]
    memo[c] = set(); out = set(); st = [c]
    while st:
        x = st.pop(); h = hier.get(x)
        if not h: continue
        for y in ([h[0]] if h[0] else []) + h[1]:
            if y not in out: out.add(y); st.append(y)
    memo[c] = out; return out

def resolve(meth, hier, o, md):
    """exact owner, then superclass chain inside the jar"""
    seen = set()
    while o and o not in seen:
        seen.add(o)
        if (o, md) in meth: return (o, md)
        h = hier.get(o); o = h[0] if h else None
    return None

def reach(meth, byname, hier, memo, start, fallback):
    prev = {start: None}; frontier = [start]; found = {}
    for depth in range(MAXD + 1):
        nxt = []
        for node in frontier:
            for (op, i) in meth.get(node, ((),))[0]:
                if op not in KIND or not i: continue
                k = KIND[op]; o, nm, d = i
                sk = sink_kind(o, nm)
                if sk and sk not in found: found[sk] = (node, '%s.%s' % (short(o), nm))
                if depth == MAXD: continue
                r = resolve(meth, hier, o, nm + d); tgt = [r] if r else []; fb = False
                if not tgt and fallback and k in ('v', 'i') and o != 'java/lang/Object':
                    tgt = [(c2, nm + d) for c2 in byname.get(nm + d, ()) if o in ancestors(hier, c2, memo)]; fb = True
                for t in tgt:
                    if t not in prev: prev[t] = (node, fb); nxt.append(t)
        if 'net' in found: break
        frontier = nxt
    for kind in ('net', 'other-net'):
        if kind in found:
            node, sinktxt = found[kind]; path = [sinktxt]; via = False
            while node:
                path.append('%s.%s' % (short(node[0]), node[1].split('(')[0]))
                pv = prev[node]
                if pv is None: break
                node, fb = pv; via = via or fb
            return kind, list(reversed(path)), via
    return 'no', None, False

def resolve_target(meth, target):
    if target == '?': return None
    head = target.split('(')[0]; c, nm = head.rsplit('.', 1); desc = target[len(head):]
    if (c, nm + desc) in meth: return (c, nm + desc)
    cands = [k for k in meth if k[0] == c and k[1].startswith(nm + '()')] if desc == '()' else []
    if not cands: return None
    cands.sort(key=lambda k: (k[1].endswith(')Ljava/lang/Object;'), k[1]))  # typed body before the bridge
    return cands[0]

def main():
    jars = sorted(glob.glob(os.path.join(MODS, '*.jar')))
    rows = []; asyncrows = []; allfails = []; summary = []
    for j in jars:
        meth, origin, fails, byname, hier = load(j); memo = {}
        allfails += fails
        found = []  # (cls, m, member, target, hint)
        wrappers = {}  # (cls, name+desc) -> (supplyAsync/runAsync, member text, hint)
        for (c, m), (ev, sites, asyncs) in sorted(meth.items()):
            for (member, nm, k, hint) in sites:
                t = find_target(ev, k, nm, {(CF, 'supplyAsync'), (CF, 'runAsync')}, meth)
                found.append((c, m, member, t, hint))
                if t == '?': wrappers[(c, m)] = (nm, member, hint)
            for mem, n_ in sorted(collections.Counter(asyncs).items()):
                asyncrows.append((origin.get(c, os.path.basename(j)), c, m, mem, n_))
        todo = list(wrappers); done = set()
        while todo:  # callers of pass-through wrappers (fixpoint)
            w = todo.pop(); done.add(w); nm, member, hint = wrappers[w]
            for (c, m), (ev, _, _) in meth.items():
                for k, (op, i) in enumerate(ev):
                    if op in (0xb6, 0xb8, 0xb9) and i and (i[0], i[1] + i[2]) == w:
                        t = find_target(ev, k, nm, {w}, meth)
                        mem2 = '%s via %s.%s' % (member, short(w[0]), w[1].split('(')[0])
                        found.append((c, m, mem2, t, hint))
                        if t == '?' and (c, m) not in wrappers:
                            wrappers[(c, m)] = (nm, mem2, hint); todo.append((c, m))
        nsite = 0; nnet = 0; nettargets = []
        for (c, m, member, target, hint) in sorted(found):
            nsite += 1
            st = resolve_target(meth, target)
            if st:
                kind, path, via = reach(meth, byname, hier, memo, st, False)
                if kind != 'net': kind, path, via = reach(meth, byname, hier, memo, st, True)
            else:
                kind, path, via = ('no(target-not-in-jar)' if target != '?' else 'no(target?)'), None, False
            ps = ' -> '.join(path) if path else ''
            if via: ps += ' [via-iface]'
            if kind == 'net': nnet += 1; nettargets.append(short(target.split('(')[0]) + (' [via-iface]' if via else ''))
            rows.append((origin.get(c, os.path.basename(j)), '%s.%s' % (c, m), member, target, hint, kind, ps))
        if nsite: summary.append((os.path.basename(j), nsite, nnet, sorted(set(nettargets))))
    print('# NET4 scan_cf: CompletableFuture.supplyAsync/runAsync call sites in %d jars' % len(jars))
    print('# columns: jar\tcaller\tmember\ttarget\texec-hint\tREACH\tpath')
    print('## SITES (%d rows)' % len(rows))
    for r in rows: print('\t'.join(r))
    for kind in ('net', 'other-net'):
        sel = [r for r in rows if r[5] == kind]
        print(); print('## REACH=%s rows (%d)' % (kind, len(sel)))
        for r in sel: print('\t'.join(r))
    print()
    print('## OTHER ASYNC (completeAsync, then*Async, ...) jar\tclass\tmethod\tmember\tcount (%d rows)' % len(asyncrows))
    for r in asyncrows: print('\t'.join(map(str, r)))
    print()
    print('## SUMMARY jar\tsites\tREACH=net\tnet targets')
    for (jn, ns, nn, t) in summary: print('%s\t%d\t%d\t%s' % (jn, ns, nn, ', '.join(t)))
    print('TOTAL\t%d\t%d' % (sum(s[1] for s in summary), sum(s[2] for s in summary)))
    print()
    print('## PARSE FAILURES (%d)' % len(allfails))
    for f in allfails: print(f)

if __name__ == '__main__':
    main()
