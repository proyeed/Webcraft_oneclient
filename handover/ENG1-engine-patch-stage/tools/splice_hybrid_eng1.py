r"""ENG1 copy of SRC3's splice_hybrid.py (SRC3\tools\splice_hybrid.py, unchanged there) with ONE addition:
p-engine-mixins is also taken from the source page, because FB5's fix C changes WebMixin.java, which is compiled into
build/mod-engine/mixin-classes.zip = page chunk p-engine-mixins. SRC3 did not take that chunk (its report said "same").
    python splice_hybrid_eng1.py <stock-b93-ota.html> <source-built html> <site wasm-gc dir> <site engine\mixin-classes.wcp.gz> <out.html>
The mixin chunk must equal the build's own site\engine\mixin-classes.wcp.gz (scripts/mod_engine/offline.py 'mixins'), which the\nsite/package step makes from build/mod-engine/mixin-classes.zip."""
import sys, os, zlib, struct, hashlib, gzip
SRC3 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools'
src = open(os.path.join(SRC3, 'splice_engine.py')).read().split("JS = (")[0]
sys.argv, argv = sys.argv[:1], sys.argv
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
stock, built, site, mixzip, out = argv[1:6]
s, b = Html(stock), Html(built)
for cid in ('p-engine', 'p-engine-classes', 'p-engine-table', 'p-engine-wasm', 'p-engine-mixins'):  # ENG1: + p-engine-mixins
    s.set_raw(cid, b.raw(cid)); print('took', cid, len(b.raw(cid)))
mx = b.raw('p-engine-mixins')
mz = open(mixzip, 'rb').read()
print('p-engine-mixins', len(mx), 'sha256', hashlib.sha256(mx).hexdigest()[:16],
      '| site mixin-classes.wcp.gz', len(mz), 'sha256', hashlib.sha256(mz).hexdigest()[:16], '| equal', mx == mz)
assert mx == mz, 'p-engine-mixins != site engine/mixin-classes.wcp.gz'
mw = gzip.decompress(b.raw('p-engine-wasm'))
assert mw == open(os.path.join(site, 'classes263m.wasm'), 'rb').read(), 'p-engine-wasm != site classes263m.wasm'
w = open(os.path.join(site, 'classes263.wasm'), 'rb').read(); assert w[:4] == b'\0asm'
old = s.raw('p-wasm'); assert old[:8] == b'MCDC001\x00'
arc = x.archive({'wasm': w}); co = zlib.compressobj(9, zlib.DEFLATED, -15); c = co.compress(arc) + co.flush()
d = b'MCDC001\x00' + struct.pack('<II', len(arc), len(c)) + c
assert x.unpack_archive(zlib.decompress(d[16:], -15))['wasm'] == w
s.set_raw('p-wasm', d); print('p-wasm: wasm', len(w), 'sha256', hashlib.sha256(w).hexdigest()[:16], '->', len(d))
eng = b.meta('minecraft-cache-key').split('_')[0]
s.refresh_hashes(engine_key=eng); s.write(out)
print('wrote', out, os.path.getsize(out), 'sha256', hashlib.sha256(open(out, 'rb').read()).hexdigest().upper(),
      'key', s.meta('minecraft-cache-key'), 'build', s.meta('minecraft-build'))
