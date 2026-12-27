r"""Write a stock Webcraft page's mod-engine wasm and engine table as plain files (gunzipped).
usage: dump_engine.py <stock.html> <outdir>"""
import sys, os, gzip
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
for cid in ('p-engine-wasm', 'p-engine-table', 'p-engine-classes'):
    b = h.raw(cid)
    if b[:2] == b'\x1f\x8b': b = gzip.decompress(b)
    open(os.path.join(out, cid + '.bin'), 'wb').write(b)
    print(cid, len(b), b[:16])
