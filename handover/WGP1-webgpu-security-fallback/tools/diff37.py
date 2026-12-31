"""WGP1: page diff b93-36s -> b93-37-wgp1. Expected: inline script 0 = old + 800's flag block, jvm js_translator =
old + 800's dispatch entry (cache tag wc-<10 hex> may differ: the 800 translator entry is keyed), nothing else.
usage: diff37.py OLD.html NEW.html"""
import sys, re, json
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
R = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback\recipes\800-WGP1-webgpu-security-fallback.json'
TAG = re.compile(rb'wc-[0-9a-f]{10}')
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
A, B = Html(sys.argv[1]), Html(sys.argv[2])
recs = json.load(open(R, encoding='utf-8'))
print('chunks whose body differs:', [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)])
ia = [b(A.inline_body(i)) for i in range(len(A.inline))]; ib = [b(B.inline_body(i)) for i in range(len(B.inline))]
print('inline scripts differ:', [i for i in range(len(ia)) if ia[i] != ib[i]])
ja, jb = A.jvm_members(), B.jvm_members(); aa, ab = A.js_all_members(), B.js_all_members()
print('jvm members differ:', sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k)))
print('js_all members differ:', sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k)))
print('boot slots differ:', [i for i, (x, y) in enumerate(zip(A.boot_slots(), B.boot_slots())) if b(x) != b(y)])
ha, hb = A.ota_hashes(), B.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k)))
t0 = ia[0].replace(b(recs[1]['anchor']), b(recs[1]['replacement']), 1)
print('inline 0: old + 800 flag entry == new:', t0 == ib[0], '| after cache-tag normalisation:', TAG.sub(b'wc-T', t0) == TAG.sub(b'wc-T', ib[0]))
tr = b(ja['js_translator']).replace(b(recs[0]['anchor']), b(recs[0]['replacement']), 1)
print('js_translator: old + 800 dispatch entry == new:', tr == b(jb['js_translator']), '| after cache-tag normalisation:', TAG.sub(b'wc-T', tr) == TAG.sub(b'wc-T', b(jb['js_translator'])))
print('cache tags old', sorted(set(t.decode() for t in TAG.findall(b(ja['js_translator'])))), 'new', sorted(set(t.decode() for t in TAG.findall(b(jb['js_translator'])))))
