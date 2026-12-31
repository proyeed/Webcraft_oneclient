"""Search webcraft-v30.html packs (gunzipped when gzip) for byte strings. Usage: python packgrep.py <pack|all> <text> [...]"""
import sys, gzip, zlib
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
from wc import Html
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v30.html')
packs = list(h.spans) if sys.argv[1] == 'all' else [sys.argv[1]]
for k in packs:
    raw = h.raw(k)
    data = raw
    if raw[:2] == b'\x1f\x8b':
        try: data = gzip.decompress(raw)
        except Exception as e: print(k, 'gunzip failed', e)
    for t in sys.argv[2:]:
        b = t.encode()
        n = data.count(b)
        i = data.find(b)
        ctx = data[max(0, i - 60):i + 80] if i >= 0 else b''
        print(k, len(data), repr(t), n, ctx[:140])
