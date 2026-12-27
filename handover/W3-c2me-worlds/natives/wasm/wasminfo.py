"""List the imports and exports of a .wasm file. usage: wasminfo.py <file.wasm>"""
import sys
b = open(sys.argv[1], 'rb').read()
assert b[:4] == b'\0asm'
p = 8
def leb():
    global p
    r = s = 0
    while True:
        x = b[p]; p += 1; r |= (x & 0x7f) << s; s += 7
        if x < 0x80: return r
def name():
    global p
    n = leb(); v = b[p:p + n].decode(); p += n; return v
while p < len(b):
    sid = b[p]; p += 1; size = leb(); end = p + size
    if sid == 2:
        for _ in range(leb()):
            m, f = name(), name(); k = b[p]; p += 1
            if k == 0: leb()
            elif k == 1: p += 1; fl = leb(); leb(); leb() if fl & 1 else None
            elif k == 2: fl = leb(); leb(); leb() if fl & 1 else None
            elif k == 3: p += 2
            print('import', m, f, ['func', 'table', 'memory', 'global'][k])
    elif sid == 7:
        for _ in range(leb()):
            f = name(); k = b[p]; p += 1; i = leb()
            print('export', f, ['func', 'table', 'memory', 'global'][k], i)
    p = end
