r"""SRC3 hybrid: release stock page + only the Java-built engine parts of the beta.93+190 source build.
    python splice_hybrid.py <stock-b93-ota.html> <source-built html> <site wasm-gc dir> <out.html>
Taken from the source page (same gzip format in both): p-engine, p-engine-classes, p-engine-table, p-engine-wasm.
Main engine: <site>/classes263.wasm (= build/engine, process_engine's output) packed in the release's p-wasm format:
MCDC001 + <rawlen, complen> + raw deflate of an MCXZ001 archive {'wasm': bytes}. Every other chunk stays the release's.
Cache key: engine part from the source page (its engine), rest recomputed (wc.refresh_hashes)."""
import sys, os, zlib, struct, hashlib, gzip
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'splice_engine.py')).read().split("JS = (")[0]
sys.argv, argv = sys.argv[:1], sys.argv
g = {}; exec(src, g); Html = g['Html']; x = g['_Html'].__init__.__globals__['x']
stock, built, site, out = argv[1:5]
s, b = Html(stock), Html(built)
for cid in ('p-engine', 'p-engine-classes', 'p-engine-table', 'p-engine-wasm'):
    s.set_raw(cid, b.raw(cid)); print('took', cid, len(b.raw(cid)))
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
print('wrote', out, os.path.getsize(out), 'key', s.meta('minecraft-cache-key'), 'build', s.meta('minecraft-build'))
