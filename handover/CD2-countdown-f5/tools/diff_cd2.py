"""CD2: page diff. usage: diff_cd2.py OLD(b93-37) NEW(b93-37 + 781) PATCHED_SLOT4 RECIPE
Every part (chunk body, inline script, jvm member, js_all member, boot slot) must be equal except boot:4 (and the chunk that
holds the boot slots); NEW boot:4 must equal PATCHED_SLOT4 byte for byte; each entry's anchor is in OLD boot:4 once and its
replacement in NEW boot:4 once, and neither anywhere else."""
import sys, json
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
O, N = Html(sys.argv[1]), Html(sys.argv[2]); P = open(sys.argv[3], 'rb').read(); R = json.load(open(sys.argv[4], encoding='utf-8'))
def parts(h):
    d = {}
    for c in h.spans: d['chunk:' + c] = b(h.body(c))
    for i in range(len(h.inline)): d['inline:%d' % i] = b(h.inline_body(i))
    if 'p-jvm' in h.spans:
        for k, v in h.jvm_members().items(): d['jvm:' + k] = b(v)
    for k, v in h.js_all_members().items(): d['js_all:' + k] = b(v)
    for i, v in enumerate(h.boot_slots()): d['boot:%d' % i] = b(v)
    return d
po, pn = parts(O), parts(N)
print('part sets equal:', set(po) == set(pn), len(po))
diff = sorted(k for k in po if po[k] != pn.get(k))
print('parts that differ:', diff)
ok = set(po) == set(pn) and pn['boot:4'] == P
print('new boot:4 == patched slot4:', pn['boot:4'] == P)
for r in R:
    a, rep = b(r['anchor']), b(r['replacement'])
    ao = {k: v.count(a) for k, v in po.items() if not k.startswith('chunk:') and a in v}
    rn = {k: v.count(rep) for k, v in pn.items() if not k.startswith('chunk:') and rep in v}
    good = ao == {'boot:4': 1} and rn == {'boot:4': 1}
    ok = ok and good
    print('%-40s anchor in old %s | replacement in new %s %s' % (r['id'], ao, rn, 'ok' if good else 'BAD'))
others = [k for k in diff if k != 'boot:4' and not k.startswith('chunk:')]
ok = ok and not others
print('non-boot:4 content parts changed:', others)
ho, hn = O.ota_hashes(), N.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ho) | set(hn) if ho.get(k) != hn.get(k)))
print('RESULT', 'PASS' if ok else 'FAIL')
