"""S32: read a wasm file's sections; map function index -> code offset and name (name section, if any).
usage: wasmnames.py WASM [funcidx ...]   prints section list, then for each idx: body offset and name."""
import sys
B = open(sys.argv[1], 'rb').read()
def leb(p):
    r = s = 0
    while True:
        b = B[p]; p += 1; r |= (b & 0x7f) << s; s += 7
        if b < 0x80: return r, p
def name(p):
    n, p = leb(p); return B[p:p + n].decode('utf8', 'replace'), p + n
p = 8; secs = []; nimp = 0; code = None; names = {}
while p < len(B):
    sid = B[p]; sz, q = leb(p + 1); secs.append((sid, q, sz))
    if sid == 2:  # imports
        cnt, r = leb(q)
        for _ in range(cnt):
            _, r = name(r); _, r = name(r); k = B[r]; r += 1
            if k == 0: _, r = leb(r); nimp += 1
            elif k == 1: r += 1; fl, r = leb(r); _, r = leb(r); r = leb(r)[1] if fl & 1 else r  # table (rough)
            elif k == 2: fl, r = leb(r); _, r = leb(r); r = leb(r)[1] if fl & 1 else r
            elif k == 3: r += 2
            elif k == 4: r += 1; _, r = leb(r)
    if sid == 10: code = q
    if sid == 0:
        nm, r = name(q)
        if nm == 'name':
            end = q + sz
            while r < end:
                sub = B[r]; ssz, r2 = leb(r + 1)
                if sub == 1:
                    cnt, t = leb(r2)
                    for _ in range(cnt):
                        i, t = leb(t); s, t = name(t); names[i] = s
                r = r2 + ssz
        secs[-1] = (sid, q, sz, nm)
    p = q + sz
print('sections', [(s[0], s[3] if len(s) > 3 else '', s[2]) for s in secs]); print('imported funcs', nimp, 'names', len(names))
want = [int(x) for x in sys.argv[2:]]
if code is not None and want:
    cnt, r = leb(code); offs = {}
    for i in range(cnt):
        sz, r2 = leb(r); offs[i + nimp] = r; r = r2 + sz
    for w in want: print(w, offs.get(w), names.get(w))
