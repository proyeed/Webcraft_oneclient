import sys
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
import wc
from wc import Html
h = Html(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\build\webcraft-v31-preview-b93-32-lithium.html')
recs = h._records(h.raw('p-ppmd'))
for r in recs: print('ppmd rec', r[0], r[3])
for cid in ('p-rest',):
    raw = h.body(cid)
    print(cid, type(raw), len(raw), raw[:16])
    try:
        a = wc.x.unpack_archive(raw); print('keys', [(k, len(v)) for k, v in a.items() if 'simd' in k or 'wasm' in k or 'wsc' in k])
    except Exception as e: print('unpack err', e)
for r in recs:
    if r[0] == b'js_all': continue
    _, order, mem, raw_len, payload, _ = r
    try:
        a = wc.x.unpack_archive(h._ppmd_decode(payload, order, mem, raw_len)); print(r[0], [(k, len(v)) for k, v in a.items()][:40])
    except Exception as e: print('err', r[0], e)
