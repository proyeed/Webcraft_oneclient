"""B36S: page diff b93-35s -> b93-36s (based on INT1 diff35.py). Expected change set, nothing else:
  1. the one inline script holding 790's anchor: old + BLK2 recipe 790 (1 entry, anchor x1) == new
  2. cache tag (wc-<10 hex>) if any
Every chunk except the one holding that inline script, every other inline script, ota hash, jvm member,
js_all member and boot slot must be byte-equal.
Dumps the new inline scripts into <dumpdir> and cuts the 790 block to <dumpdir>\\cut790.js for BLK2's h790.js.
usage: diff36.py OLD.html NEW.html <dumpdir>"""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
R790 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B36S-b93-36-stage\inputs\r790\790-BLK2-black-screen-message.json'
TAG = re.compile(rb'wc-[0-9a-f]{10}')
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
old_p, new_p, dump = sys.argv[1:4]
A, B = Html(old_p), Html(new_p)
print('chunks old', len(A.spans), 'new', len(B.spans), 'same ids', sorted(A.spans) == sorted(B.spans))
print('chunks whose body differs:', [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)])
ia = [b(A.inline_body(i)) for i in range(len(A.inline))]; ib = [b(B.inline_body(i)) for i in range(len(B.inline))]
print('inline scripts', len(ia), len(ib), 'differ:', [i for i in range(min(len(ia), len(ib))) if ia[i] != ib[i]])
ha, hb = A.ota_hashes(), B.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k)))
ja, jb = A.jvm_members(), B.jvm_members(); aa, ab = A.js_all_members(), B.js_all_members()
print('jvm members', len(ja), len(jb), 'differ:', sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k)))
print('js_all members', len(aa), len(ab), 'differ:', sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k)))
sa, sb = A.boot_slots(), B.boot_slots()
print('boot slots', len(sa), len(sb), 'differ:', [i for i, (x, y) in enumerate(zip(sa, sb)) if x != y])
recs = json.load(open(R790, encoding='utf-8'))
assert len(recs) == 1
e = recs[0]; anc, rep = e['anchor'].encode('utf-8'), e['replacement'].encode('utf-8')
hits = [(i, s.count(anc)) for i, s in enumerate(ia) if anc in s]
print('790', e['id'], 'target', e['target'], 'anchor hits in old inline scripts (index, count):', hits)
assert len(hits) == 1 and hits[0][1] == 1
k = hits[0][0]
exp = ia[k].replace(anc, rep, 1)
print('790 applied to old inline %d: 1 | old+790 == new inline %d: %s | equal after cache-tag normalisation: %s'
      % (k, k, exp == ib[k], TAG.sub(b'wc-T', exp) == TAG.sub(b'wc-T', ib[k])))
code = rep[:-len(anc)]
pos = ib[k].find(code)
print('790 block in new x%d; directly before the CR1 block: %s' % (ib[k].count(code), pos >= 0 and ib[k].find(anc) == pos + len(code)))
print('cache tags old', sorted(set(t.decode() for t in TAG.findall(b(ja['js_translator'])))),
      'new', sorted(set(t.decode() for t in TAG.findall(b(jb['js_translator'])))))
os.makedirs(dump, exist_ok=True)
for i, v in enumerate(ib): open(os.path.join(dump, 'inline%d.js' % i), 'wb').write(v)
open(os.path.join(dump, 'cut790.js'), 'wb').write(ib[k][pos:pos + len(code)])
print('dumped to', dump)
