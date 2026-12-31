"""B41: page diff b93-40 -> b93-41. usage: diff41.py OLD(b93-40) NEW(b93-41) DUMPDIR [LATCH1_v3_PAGE]
Proves NEW = OLD with recipe 811 v2 replaced by 811 v3 and nothing else:
 - every non-container part (inline script, jvm member, js_all member, boot slot) is byte-equal, except jvm:js_translator;
 - jvm:js_translator: v2's replacement is in OLD exactly once; OLD with it swapped for v3's replacement == NEW
   (cache tag wc-<10 hex> normalised); v2 and v3 have the same id and anchor;
 - v3's replacement is in NEW exactly once, v2's 0 times; 810's replacement still exactly once;
 - optional: NEW translator == LATCH1's b93-40-latch1v3 translator, tag-normalised;
 - containers / ota-hash keys that differ are listed.
Writes inline_0.js, js_all_runtime.js, jvm_js_translator.js and boot_4.js of NEW into DUMPDIR (for node --check)."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
F = r'\inputs\r811\811-LATCH1-countdownlatch-waits-on-fibers.json'
V2 = json.load(open(H + r'\B40-b93-40-build' + F, encoding='utf-8'))
V3 = json.load(open(H + r'\B41-b93-41-build' + F, encoding='utf-8'))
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
assert len(V2) == len(V3) == 1
for a, c in zip(V2, V3):
    assert a['target'] == c['target'] == 'jvm:js_translator.js'
    print('811 id v2', a['id'], '| v3', c['id'], '| same id:', a['id'] == c['id'], '| same anchor:', a['anchor'] == c['anchor'])
    if a['id'] != c['id'] or a['anchor'] != c['anchor']: bad.append('id/anchor')
exp = po[T]
for a, c in zip(V2, V3):
    k = exp.count(b(a['replacement']))
    print('  v2 replacement in OLD %s: %d' % (T, k))
    if k != 1: bad.append('v2 rep in OLD')
    exp = exp.replace(b(a['replacement']), b(c['replacement']), 1)
for k in sorted(po):
    if k.startswith('chunk:'): continue
    if k == T:
        ok = n(exp) == n(pn[k]); print('%-24s OLD with 811 v2->v3 == NEW (tag-normalised): %s; raw equal: %s' % (k, ok, exp == pn[k]))
    else:
        ok = po[k] == pn[k]
        if not ok: print('%-24s CHANGED (not expected)' % k)
    if not ok: bad.append(k)
print('non-container parts byte-equal except', T, ':', all(po[k] == pn[k] for k in po if not k.startswith('chunk:') and k != T))
for k in sorted(po):
    if k.startswith('chunk:') and po[k] != pn[k]: print('container differs:', k)
for nm, R, want in (('811v3', V3, 1), ('811v2', V2, 0), ('810', R810, 1)):
    for r in R:
        c = pn[T].count(b(r['replacement']))
        print('replacement %s %-45s in NEW translator: %d (want %d)' % (nm, r['id'], c, want))
        if c != want: bad.append('rep %s %s' % (nm, r['id']))
for m in (b'LATCH1', b'latchDef.engine=!0'):
    print('marker', m.decode(), 'in OLD translator:', po[T].count(m), '| NEW:', pn[T].count(m))
if len(sys.argv) > 4:
    sc = Html(sys.argv[4]); st = b(sc.jvm_members()['js_translator'])
    ok = n(st) == n(pn[T]); print('NEW translator == LATCH1 b93-40-latch1v3 translator (tag-normalised):', ok)
    if not ok: bad.append('vs LATCH1')
    del sc, st
print('cache tags OLD', sorted(set(t.decode() for t in TAG.findall(po[T]))), 'NEW', sorted(set(t.decode() for t in TAG.findall(pn[T]))))
for k in ('inline:0', 'js_all:runtime', T, 'boot:4'):
    open(os.path.join(dump, k.replace(':', '_') + '.js'), 'wb').write(pn[k])
print('RESULT', 'PASS' if not bad else 'FAIL ' + repr(bad))
