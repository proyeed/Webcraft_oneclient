"""B39: page diff b93-38 -> b93-39. usage: diff39.py OLD(b93-38) NEW(b93-39) DUMPDIR [SCN1_810ONLY_PAGE]
Proves NEW = OLD + SCN1 recipe 810 + CD2 recipe 781 and nothing else:
 - every non-container part (inline script, jvm member, js_all member, boot slot) is byte-equal, except jvm:js_translator and boot:4;
 - jvm:js_translator: OLD with 810's anchor (in OLD exactly once) replaced by 810's replacement == NEW (cache tag wc-<10 hex> normalised);
 - boot:4: OLD with 781's 13 anchors replaced in recipe order (each anchor exactly once at its turn) == NEW, raw bytes;
   NEW boot:4 is also compared with CD2's slot4-patched.bin (the slot CD2's replay ran on);
 - each replacement is in NEW's part exactly once; 811's marker text is absent;
 - optional: NEW translator == SCN1's b93-38-scn1a-810only translator (tag-normalised);
 - containers / ota-hash keys that differ are listed.
Writes inline_0.js, js_all_runtime.js, jvm_js_translator.js and boot_4.js of NEW into DUMPDIR (for node --check)."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
B = H + r'\B39-b93-39-build'
R810 = json.load(open(B + r'\inputs\r810\810-SCN1-bel-same-thread-on-fibers.json', encoding='utf-8'))
R781 = json.load(open(B + r'\inputs\r781\781-CD2-countdown-f5.json', encoding='utf-8'))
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
T, S4 = 'jvm:js_translator', 'boot:4'
assert all(r['target'] == 'jvm:js_translator.js' for r in R810) and all(r['target'] == 'boot:4' for r in R781)
print('810 entries:', [r['id'] for r in R810], '| 781 entries:', len(R781))
exp = {T: po[T], S4: po[S4]}
for k, R in ((T, R810), (S4, R781)):
    for r in R:
        c = exp[k].count(b(r['anchor']))
        print('  anchor %-40s in %s before it: %d' % (r['id'], k, c))
        if c != 1: bad.append('anchor ' + r['id'])
        exp[k] = exp[k].replace(b(r['anchor']), b(r['replacement']), 1)
for k in sorted(po):
    if k.startswith('chunk:'): continue
    if k == T:
        ok = n(exp[k]) == n(pn[k]); print('%-24s OLD + 810 == NEW (tag-normalised): %s; raw equal: %s' % (k, ok, exp[k] == pn[k]))
    elif k == S4:
        ok = exp[k] == pn[k]; print('%-24s OLD + 781 == NEW (raw bytes): %s' % (k, ok))
    else:
        ok = po[k] == pn[k]
        if not ok: print('%-24s CHANGED (not expected)' % k)
    if not ok: bad.append(k)
print('non-container parts byte-equal except', T, 'and', S4, ':', all(po[k] == pn[k] for k in po if not k.startswith('chunk:') and k not in (T, S4)))
for k in sorted(po):
    if k.startswith('chunk:') and po[k] != pn[k]: print('container differs:', k)
for k, R in ((T, R810), (S4, R781)):
    for r in R:
        c = pn[k].count(b(r['replacement']))
        print('replacement %-40s in NEW %s: %d' % (r['id'], k, c))
        if c != 1: bad.append('rep ' + r['id'])
for m in (b'SCN1-811', b'scn2Fiber', b'_scn2Latch'):
    c = pn[T].count(m); print('811 marker', m.decode(), 'in NEW translator:', c)
    if c: bad.append('811 marker ' + m.decode())
cd2 = open(H + r'\CD2-countdown-f5\src\slot4-patched.bin', 'rb').read()
print('NEW boot:4 == CD2 slot4-patched.bin:', pn[S4] == cd2, '| OLD boot:4 == CD2 slot4-b37L.bin:', po[S4] == open(H + r'\CD2-countdown-f5\src\slot4-b37L.bin', 'rb').read())
if pn[S4] != cd2: bad.append('boot:4 vs CD2')
if len(sys.argv) > 4:
    sc = Html(sys.argv[4]); st = b(sc.jvm_members()['js_translator'])
    ok = n(st) == n(pn[T]); print('NEW translator == SCN1 810-only translator (tag-normalised):', ok)
    if not ok: bad.append('vs SCN1 810only')
    del sc, st
print('cache tags OLD', sorted(set(t.decode() for t in TAG.findall(po[T]))), 'NEW', sorted(set(t.decode() for t in TAG.findall(pn[T]))))
for k in ('inline:0', 'js_all:runtime', T, S4):
    open(os.path.join(dump, k.replace(':', '_') + '.js'), 'wb').write(pn[k])
print('RESULT', 'PASS' if not bad else 'FAIL ' + repr(bad))
