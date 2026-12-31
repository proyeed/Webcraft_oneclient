"""INT1: page diff b93-34s -> b93-35s. Expected change set, nothing else:
  1. boot slot 4: old slot 4 + CD1 recipe 780 (4 entries, anchor x1 each, in file order) == new slot 4
  2. cache tag (wc-<10 hex>) if any
Every other chunk, inline script, ota hash, jvm member, js_all member and boot slot must be byte-equal.
Dumps new translator, bridge, js_all members and boot slots into <dumpdir> for node --check and CD1's harness.
usage: diff35.py OLD.html NEW.html <dumpdir>"""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
R780 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\INT1-b93-35-stage\inputs\r780\780-CD1-countdown-b93.json'
TAG = re.compile(rb'wc-[0-9a-f]{10}')
old_p, new_p, dump = sys.argv[1:4]
A, B = Html(old_p), Html(new_p)
print('chunks old', len(A.spans), 'new', len(B.spans), 'same ids', sorted(A.spans) == sorted(B.spans))
print('chunks whose body differs:', [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)])
print('inline scripts', len(A.inline), len(B.inline), 'differ:', [i for i in range(min(len(A.inline), len(B.inline))) if A.inline_body(i) != B.inline_body(i)])
ha, hb = A.ota_hashes(), B.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k)))
ja, jb = A.jvm_members(), B.jvm_members(); aa, ab = A.js_all_members(), B.js_all_members()
print('jvm members', len(ja), len(jb), 'differ:', sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k)))
print('js_all members', len(aa), len(ab), 'differ:', sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k)))
sa, sb = A.boot_slots(), B.boot_slots()
print('boot slots', len(sa), len(sb), 'differ:', [i for i, (a, b) in enumerate(zip(sa, sb)) if a != b])
exp = sa[4] if isinstance(sa[4], str) else sa[4].decode('utf-8')
n = 0
for e in json.load(open(R780, encoding='utf-8')):
    assert e['target'] == 'boot:4', e['target']
    c = exp.count(e['anchor']); print('780', e['id'], 'anchor in old slot4 x', c); assert c == 1
    exp = exp.replace(e['anchor'], e['replacement'], 1); n += 1
got = sb[4] if isinstance(sb[4], bytes) else sb[4].encode('utf-8')
expb = exp.encode('utf-8')
print('780 entries applied to old slot4:', n, '| old+780 == new slot4:', expb == got,
      '| equal after cache-tag normalisation:', TAG.sub(b'wc-T', expb) == TAG.sub(b'wc-T', got))
print('cache tags old', sorted(set(t.decode() for s in (ja['js_translator'],) for t in TAG.findall(s))),
      'new', sorted(set(t.decode() for t in TAG.findall(jb['js_translator']))))
os.makedirs(dump, exist_ok=True)
for k, v in jb.items(): open(os.path.join(dump, 'jvm_' + k + '.js'), 'wb').write(v)
for k, v in ab.items(): open(os.path.join(dump, 'js_all_' + k), 'wb').write(v)
for i, v in enumerate(sb): open(os.path.join(dump, 'slot%d.bin' % i), 'wb').write(v if isinstance(v, bytes) else v.encode('utf-8'))
print('dumped to', dump)
