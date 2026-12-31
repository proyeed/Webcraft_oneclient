import sys, zlib, struct, base64, hashlib, os
sys.path.insert(0, os.path.dirname(__file__))
from chunks import chunks


def slots(body):
    raw = zlib.decompress(base64.b64decode(body.replace(b'\n', b'').replace(b' ', b'')), -15)
    cnt = struct.unpack_from('<I', raw)[0]; lens = struct.unpack_from(f'<{cnt}I', raw, 4); off = 4 + 4 * cnt; out = []
    for L in lens: out.append(raw[off:off + L]); off += L
    return out


a = slots(chunks(sys.argv[1])['p-boot'][1]); b = slots(chunks(sys.argv[2])['p-boot'][1])
outdir = sys.argv[3] if len(sys.argv) > 3 else None
for i in range(max(len(a), len(b))):
    sa = a[i] if i < len(a) else b''; sb = b[i] if i < len(b) else b''
    print(i, len(sa), len(sb), 'same' if sa == sb else 'DIFF', sa[:60])
    if outdir:
        os.makedirs(outdir, exist_ok=True)
        open(os.path.join(outdir, 'a-slot%d.bin' % i), 'wb').write(sa)
        open(os.path.join(outdir, 'b-slot%d.bin' % i), 'wb').write(sb)
