import sys, struct, zlib, lzma, hashlib
src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html')
def unc(d):
    m = d[:8]; rl, cl = struct.unpack_from('<II', d, 8); body = d[16:16+cl]
    return zlib.decompress(body, -15) if m == b'MCDC001\x00' else lzma.decompress(body)
for i, sl in enumerate(s.boot_slots()):
    if b'callInFiber' in sl: print('boot', i)
for k, v in s.js_all_members().items():
    if b'callInFiber' in v: print('js_all', k, len(v))
r = x.unpack_archive(unc(s.raw('p-rest')))
for k, v in r.items():
    if b'callInFiber' in v: print('rest', k, len(v))
for i in range(len(s.inline)):
    b = s.inline_body(i)
    if b'callInFiber' in (b if isinstance(b, bytes) else b.encode()): print('inline', i)
