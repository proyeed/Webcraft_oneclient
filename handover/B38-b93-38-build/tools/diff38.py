"""B38: page diff b93-37 -> b93-38. usage: diff38.py OLD(b93-37) NEW(b93-38) DUMPDIR
Proves NEW = OLD with NET4's recipe 740 swapped for NET5's 740b and nothing else:
 - every non-container part (inline script, jvm member, js_all member, boot slot) must be byte-equal, except jvm:js_translator;
 - jvm:js_translator: OLD with each changed 740 entry's replacement swapped for 740b's (each exactly once) must equal NEW
   (cache tag wc-<10 hex> normalised);
 - every 740b replacement is in NEW exactly once; the old 740 a-helper replacement is in OLD once and in NEW 0 times;
 - chunk containers (p-jvm, ...) may differ only if a member inside them differs (reported); ota-hash keys that differ are listed.
Writes inline_0.js, js_all_runtime.js and jvm_js_translator.js of NEW into DUMPDIR (for node --check and NET5's harnesses)."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
R0 = json.load(open(H + r'\B34S-b93-34-stage\inputs\r740\740-NET4-gate-async-futures.json', encoding='utf-8'))
R1 = json.load(open(H + r'\B38-b93-38-build\inputs\r740b\740-NET4-gate-async-futures.json', encoding='utf-8'))
TAG = re.compile(rb'wc-[0-9a-f]{10}')
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
def n(x): return TAG.sub(b'wc-T', b(x))
O, N = Html(sys.argv[1]), Html(sys.argv[2]); dump = sys.argv[3]; os.makedirs(dump, exist_ok=True)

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
bad = []
print('part sets equal:', set(po) == set(pn), len(po))
if set(po) != set(pn): bad.append('part sets')
assert [r['id'] for r in R0] == [r['id'] for r in R1]
assert all(a['anchor'] == c['anchor'] and a['target'] == c['target'] for a, c in zip(R0, R1))
changed = [(a, c) for a, c in zip(R0, R1) if a['replacement'] != c['replacement']]
print('740 -> 740b entries with a changed replacement:', [a['id'] for a, c in changed], '| anchors and targets equal: True | entries', len(R1))
T = 'jvm:js_translator'
exp = po[T]
for a, c in changed:
    k = exp.count(b(a['replacement'])); print('  old replacement', a['id'], 'in b93-37:', k)
    if k != 1: bad.append('old rep count ' + a['id'])
    exp = exp.replace(b(a['replacement']), b(c['replacement']), 1)
for k in sorted(po):
    if k.startswith('chunk:'): continue
    if k == T:
        ok = n(exp) == n(pn[k]); print('%-24s 740 -> 740b swap applied to b93-37 == b93-38 (tag-normalised): %s; raw equal: %s' % (k, ok, exp == pn[k]))
    else:
        ok = po[k] == pn[k]
        if not ok: print('%-24s CHANGED (not expected)' % k)
    if not ok: bad.append(k)
print('non-container parts byte-equal except', T, ':', all(po[k] == pn[k] for k in po if not k.startswith('chunk:') and k != T))
for k in sorted(po):
    if k.startswith('chunk:') and po[k] != pn[k]: print('container differs:', k)
for r in R1:
    c = pn[T].count(b(r['replacement']))
    print('740b replacement', r['id'], 'in b93-38 translator:', c)
    if c != 1: bad.append('rep ' + r['id'])
for a, c in changed:
    k = pn[T].count(b(a['replacement'])); print('old 740 replacement', a['id'], 'in b93-38:', k)
    if k: bad.append('old rep left ' + a['id'])
for m in (b'net5Peek', b'net5Is'):
    print('marker', m.decode(), 'b93-37:', po[T].count(m), 'b93-38:', pn[T].count(m))
print('cache tags b93-37', sorted(set(t.decode() for t in TAG.findall(po[T]))), 'b93-38', sorted(set(t.decode() for t in TAG.findall(pn[T]))))
ho, hn = O.ota_hashes(), N.ota_hashes()
print('ota-hash keys that differ old->new:', sorted(k for k in set(ho) | set(hn) if ho.get(k) != hn.get(k)))
for k in ('inline:0', 'js_all:runtime', T):
    open(os.path.join(dump, k.replace(':', '_') + '.js'), 'wb').write(pn[k])
print('RESULT', 'PASS' if not bad else 'FAIL ' + repr(bad))
