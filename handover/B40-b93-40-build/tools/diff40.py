"""B40: page diff b93-39 -> b93-40. usage: diff40.py OLD(b93-39) NEW(b93-40) DUMPDIR [LATCH1_PAGE]
Proves NEW = OLD + LATCH1 recipe 811 and nothing else:
 - every non-container part (inline script, jvm member, js_all member, boot slot) is byte-equal, except jvm:js_translator;
 - jvm:js_translator: OLD with 811's anchor (in OLD exactly once) replaced by 811's replacement == NEW (cache tag wc-<10 hex> normalised);
 - 811's replacement is in NEW's translator exactly once; 810's replacement still exactly once;
 - optional: NEW translator == LATCH1's b93-38-latch1 translator (b93-38 + 810 + 811; 781 is in boot:4 only), tag-normalised;
 - containers / ota-hash keys that differ are listed.
Writes inline_0.js, js_all_runtime.js, jvm_js_translator.js and boot_4.js of NEW into DUMPDIR (for node --check)."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
B = H + r'\B40-b93-40-build'
R811 = json.load(open(B + r'\inputs\r811\811-LATCH1-countdownlatch-waits-on-fibers.json', encoding='utf-8'))
R810 = json.load(open(H + r'\B39-b93-39-build\inputs\r810\810-SCN1-bel-same-thread-on-fibers.json', encoding='utf-8'))
TAG = re.compile(rb'wc-[0-9a-f]{10}')
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
def n(x): return TAG.sub(b'wc-T', b(x))
def parts(h):
    d = {}
    for c in h.spans: d['chunk:' + c] = b(h.body(c))
    for i in range(len(h.inline)): d['inline:%d' % i] = b(h.inline_body(i))
    if 'p-jvm' in h.spans:
        for k, v in h.jvm_members().items(): d['jvm:' + k] = b(v)
    for k, v in h.js_all_members().items(): d['js_all:' + k] = b(v)
    for i, v in enumerate(h.boot_slots()): d['boot:%d' % i] = b(v)
    return d
O, N = Html(sys.argv[1]), Html(sys.argv[2]); dump = sys.argv[3]; os.makedirs(dump, exist_ok=True)
po, pn = parts(O), parts(N)
ho, hn = O.ota_hashes(), N.ota_hashes()
print('ota-hash keys that differ old->new:', sorted(k for k in set(ho) | set(hn) if ho.get(k) != hn.get(k)))
del O, N
bad = []
print('part sets equal:', set(po) == set(pn), len(po))
if set(po) != set(pn): bad.append('part sets')
T = 'jvm:js_translator'
assert all(r['target'] == 'jvm:js_translator.js' for r in R811)
print('811 entries:', [r['id'] for r in R811])
exp = po[T]
for r in R811:
    c = exp.count(b(r['anchor']))
    print('  anchor %-45s in OLD %s: %d' % (r['id'], T, c))
    if c != 1: bad.append('anchor ' + r['id'])
    exp = exp.replace(b(r['anchor']), b(r['replacement']), 1)
for k in sorted(po):
    if k.startswith('chunk:'): continue
    if k == T:
        ok = n(exp) == n(pn[k]); print('%-24s OLD + 811 == NEW (tag-normalised): %s; raw equal: %s' % (k, ok, exp == pn[k]))
    else:
        ok = po[k] == pn[k]
        if not ok: print('%-24s CHANGED (not expected)' % k)
    if not ok: bad.append(k)
print('non-container parts byte-equal except', T, ':', all(po[k] == pn[k] for k in po if not k.startswith('chunk:') and k != T))
for k in sorted(po):
    if k.startswith('chunk:') and po[k] != pn[k]: print('container differs:', k)
for nm, R in (('811', R811), ('810', R810)):
    for r in R:
        c = pn[T].count(b(r['replacement']))
        print('replacement %s %-45s in NEW translator: %d' % (nm, r['id'], c))
        if c != 1: bad.append('rep ' + r['id'])
for m in (b'LATCH1',):
    print('marker', m.decode(), 'in OLD translator:', po[T].count(m), '| NEW:', pn[T].count(m))
if len(sys.argv) > 4:
    sc = Html(sys.argv[4]); st = b(sc.jvm_members()['js_translator'])
    ok = n(st) == n(pn[T]); print('NEW translator == LATCH1 b93-38-latch1 translator (tag-normalised):', ok)
    if not ok: bad.append('vs LATCH1')
    del sc, st
print('cache tags OLD', sorted(set(t.decode() for t in TAG.findall(po[T]))), 'NEW', sorted(set(t.decode() for t in TAG.findall(pn[T]))))
for k in ('inline:0', 'js_all:runtime', T, 'boot:4'):
    open(os.path.join(dump, k.replace(':', '_') + '.js'), 'wb').write(pn[k])
print('RESULT', 'PASS' if not bad else 'FAIL ' + repr(bad))
