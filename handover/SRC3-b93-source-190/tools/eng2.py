import sys, os, struct, zlib, hashlib, json
src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; o = H + r'\SRC3-b93-source-190\eng'; os.makedirs(o, exist_ok=True)
s = Html(H + r'\B8-b93\build\stock-b93-ota.html')
d = s.raw('p-wasm'); rl, cl = struct.unpack_from('<II', d, 8)
ws = x.unpack_archive(zlib.decompress(d[16:16+cl], -15))['wasm']; open(o + r'\release.wasm', 'wb').write(ws)
def leb(d, p):
    r = sh = 0
    while True:
        b = d[p]; p += 1; r |= (b & 0x7f) << sh; sh += 7
        if b < 0x80: return r, p
def nm(d, p):
    n, p = leb(d, p); return d[p:p+n].decode('utf-8', 'replace'), p + n
def info(d):
    p = 8; secs = []
    while p < len(d):
        sid = d[p]; size, q = leb(d, p + 1); secs.append((sid, q, size)); p = q + size
    imps, exps, customs = [], [], []
    for sid, q, size in secs:
        if sid == 0: customs.append((nm(d, q)[0], size))
        if sid == 2:
            n, r = leb(d, q)
            for _ in range(n):
                m, r = nm(d, r); f, r = nm(d, r); k = d[r]; r += 1
                if k == 0: t, r = leb(d, r); imps.append((m, f, 'func', t))
                elif k == 3:
                    vt = d[r]; r += 1
                    if vt in (0x63, 0x64): _, r = leb(d, r)
                    r += 1; imps.append((m, f, 'global', vt))
                elif k == 2:
                    fl = d[r]; r += 1; _, r = leb(d, r)
                    if fl & 1: _, r = leb(d, r)
                    imps.append((m, f, 'mem', 0))
                elif k == 4: r += 1; _, r = leb(d, r); imps.append((m, f, 'tag', 0))
                else: raise SystemExit('import kind %d' % k)
        if sid == 7:
            n, r = leb(d, q)
            for _ in range(n):
                f, r = nm(d, r); k = d[r]; r += 1; i, r = leb(d, r); exps.append((f, k))
    return [(s_, sz) for s_, _, sz in secs], imps, exps, customs
src_w = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\wasm-gc\classes263.wasm', 'rb').read()
A, B = info(ws), info(src_w)
print('release sections', A[0]); print('src     sections', B[0]); print('customs', A[3], B[3])
ia = [(m, f, k) for m, f, k, _ in A[1]]; ib = [(m, f, k) for m, f, k, _ in B[1]]
print('imports release', len(ia), 'src', len(ib), 'same names+order:', ia == ib)
sa, sb = set(ia), set(ib); print(' only release', sorted(sa - sb)[:20]); print(' only src', sorted(sb - sa)[:20])
mods = {}
for m, f, k in ib: mods[m] = mods.get(m, 0) + 1
print(' src import modules', mods)
ea, eb = [e[0] for e in A[2]], [e[0] for e in B[2]]
print('exports release', len(ea), 'src', len(eb), 'same set:', set(ea) == set(eb)); print(' only release', sorted(set(ea) - set(eb))[:20]); print(' only src', sorted(set(eb) - set(ea))[:20])
json.dump({'release': ia, 'src': ib}, open(o + r'\imports.json', 'w'))
