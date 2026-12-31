import sys, struct, zlib, lzma, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
import wc
from wc import Html
h = Html(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
d = h.raw('p-rest'); m = d[:8]; rl, cl = struct.unpack_from('<II', d, 8); body = d[16:16+cl]
u = zlib.decompress(body, -15) if m == b'MCDC001\x00' else lzma.decompress(body)
r = wc.x.unpack_archive(u)
for k, v in r.items():
    print(k, len(v))
    if 'simd' in k: open(os.path.join(out, k), 'wb').write(v)
