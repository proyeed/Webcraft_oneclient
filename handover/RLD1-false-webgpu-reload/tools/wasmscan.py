"""Scan the engine wasm (src\\p-engine-wasm.bin): sections, imports, function names; find functions that contain
i32.const 300 and call the healthFlags import / reloadWithWebGl.  usage: python wasmscan.py [name-substring ...]"""
import sys, struct
W = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\src\p-engine-wasm.bin'
d = open(W, 'rb').read()


def leb(p):
    r = s = 0
    while True:
        b = d[p]; p += 1; r |= (b & 0x7f) << s; s += 7
        if b < 0x80: return r, p


def name(p):
    n, p = leb(p); return d[p:p + n].decode('utf-8', 'replace'), p + n


p = 8; secs = []
while p < len(d):
    sid = d[p]; size, q = leb(p + 1); secs.append((sid, q, size)); p = q + size
print('sections', [(s, sz) for s, _, sz in secs])
nimp_f = 0; imports = []
for sid, q, size in secs:
    if sid == 2:
        n, r = leb(q)
        for _ in range(n):
            m, r = name(r); f, r = name(r); kind = d[r]; r += 1
            if kind == 0:
                t, r = leb(r); imports.append((m, f)); nimp_f += 1
            elif kind == 1:
                r += 1; fl, r = leb(r); r = leb(r)[1] if fl & 1 else r; _, r = leb(r) if False else (0, r)
                raise SystemExit('table import not handled')
            elif kind == 2:
                fl = d[r]; r += 1; _, r = leb(r)
                if fl & 1: _, r = leb(r)
            elif kind == 3:
                # global: valtype (may be ref type with heap type) + mut
                vt = d[r]; r += 1
                if vt in (0x63, 0x64): _, r = leb(r)
                r += 1
            elif kind == 4:
                r += 1; _, r = leb(r)
print('function imports', nimp_f)
fnames = {}
for sid, q, size in secs:
    if sid == 0:
        nm, r = name(q)
        if nm == 'name':
            end = q + size
            while r < end:
                sub = d[r]; sz, r2 = leb(r + 1)
                if sub == 1:
                    n, x = leb(r2)
                    for _ in range(n):
                        i, x = leb(x); s, x = name(x); fnames[i] = s
                r = r2 + sz
print('named functions', len(fnames))
code = [s for s in secs if s[0] == 10][0]
n, r = leb(code[1]); bodies = []
for i in range(n):
    sz, r2 = leb(r); bodies.append((nimp_f + i, r2, sz)); r = r2 + sz
import re
pats = sys.argv[1:] or ['WebMain']
for fi, off, sz in bodies:
    nm = fnames.get(fi, '')
    if any(x in nm for x in pats):
        b = d[off:off + sz]
        print(fi, nm, 'off', off, 'size', sz, 'const300 at', [off + m.start() for m in re.finditer(b'\x41\xac\x02', b)][:10])
for i, (m, f) in enumerate(imports):
    if 'health' in f.lower() or 'health' in m.lower(): print('import', i, m, f)
