import sys, os, struct, lzma, zlib, hashlib
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\scripts')
src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; o = H + r'\SRC3-b93-source-190\eng'; os.makedirs(o, exist_ok=True)
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
def unc(d):
    m = d[:8]; rl, cl = struct.unpack_from('<II', d, 8); body = d[16:16+cl]
    return zlib.decompress(body, -15) if m == b'MCDC001\x00' else lzma.decompress(body)
ws = x.unpack_archive(unc(s.raw('p-wasm')))['wasm']
import wsc05, make_offline
mb = x.unpack_archive(unc(b.raw('p-wasm')))
data = mb['wsc05']
try:
    wb = wsc05.unpack_wsc05(data, ppmd_decode=make_offline.ppmd7_decode)
except Exception as e:
    print('unpack err', e); raise
open(o + r'\release.wasm', 'wb').write(ws); open(o + r'\src.wasm', 'wb').write(wb)
print('release wasm', len(ws), hashlib.sha256(ws).hexdigest()[:16], 'src wasm', len(wb), hashlib.sha256(wb).hexdigest()[:16])
f = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\wasm-gc\classes263.wasm'
if os.path.exists(f): print('site wasm', os.path.getsize(f))
for nm, h in (('release', s), ('src', b)):
    hits = []
    for i, sl in enumerate(h.boot_slots()):
        if b'callInFiber' in sl: hits.append('boot%d' % i)
    for k, v in h.js_all_members().items():
        if b'callInFiber' in v: hits.append('js_all:' + str(k))
    r = x.unpack_archive(unc(h.raw('p-rest')))
    for k, v in r.items():
        if b'callInFiber' in v: hits.append('rest:' + k)
    print(nm, 'callInFiber in', hits)
