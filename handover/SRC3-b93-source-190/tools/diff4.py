import sys, os, struct, lzma, zlib
src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
def unc(d):
    m = d[:8]; rl, cl = struct.unpack_from('<II', d, 8); body = d[16:16+cl]
    if m == b'MCDC001\x00': return zlib.decompress(body, -15)
    if m == b'MCXC001\x00': return lzma.decompress(body)
    return None
for cid in ('p-rest', 'p-wasm', 'p-lang'):
    for nm, h in (('stock', s), ('src', b)):
        d = h.raw(cid); m = d[:8]
        try: u = unc(d); print(cid, nm, m, len(d), 'raw', len(u) if u else None, u[:12] if u else '')
        except Exception as e: print(cid, nm, m, 'err', e)
        try:
            if u:
                mem = x.unpack_archive(u); print('   members', {k: len(v) for k, v in list(mem.items())[:30]})
        except Exception as e: print('   not archive', e)
