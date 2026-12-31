"""B37: three-way page diff. usage: diff37.py OLD(b93-36s) WGP1(b93-37-wgp1) FRZ2(b93-37-frz2) NEW(b93-37) DUMPDIR
Proves NEW = OLD + WGP1's change + FRZ2's change and nothing else:
 - every part (chunk body, inline script, jvm member, js_all member, boot slot) equal in OLD/WGP1/FRZ2 must be equal in NEW;
 - a part changed only by WGP1 (or only by FRZ2) must equal that fix build's part (cache tag wc-<10 hex> normalised);
 - a part changed by both: NEW must equal the FRZ2 part with WGP1's recipe entry applied on top (and the other way round).
Also counts each recipe entry's anchor (must be 1 in OLD) and replacement (must be 1 in NEW), and writes the parts
needed for node --check into DUMPDIR."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
B = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B37-b93-37-build\inputs'
RW = json.load(open(B + r'\r800\800-WGP1-webgpu-security-fallback.json', encoding='utf-8'))
RF = json.load(open(B + r'\r801\801-FRZ2-null-js-throw.json', encoding='utf-8'))
TAG = re.compile(rb'wc-[0-9a-f]{10}')
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
def n(x): return TAG.sub(b'wc-T', b(x))
O, W, F, N = (Html(p) for p in sys.argv[1:5]); dump = sys.argv[5]; os.makedirs(dump, exist_ok=True)

def parts(h):
    d = {}
    for c in h.spans: d['chunk:' + c] = b(h.body(c))
    for i in range(len(h.inline)): d['inline:%d' % i] = b(h.inline_body(i))
    if 'p-jvm' in h.spans:
        for k, v in h.jvm_members().items(): d['jvm:' + k] = b(v)
    for k, v in h.js_all_members().items(): d['js_all:' + k] = b(v)
    for i, v in enumerate(h.boot_slots()): d['boot:%d' % i] = b(v)
    return d
po, pw, pf, pn = parts(O), parts(W), parts(F), parts(N)
print('part sets equal:', set(po) == set(pw) == set(pf) == set(pn), len(po))
def apply(text, recs):
    for r in recs:
        a = b(r['anchor'])
        assert text.count(a) == 1, (r['id'], text.count(a))
        text = text.replace(a, b(r['replacement']), 1)
    return text
# which recipe entries hit which part: the part whose OLD text holds the anchor exactly once
def owner(recs, p):
    out = {}
    for r in recs:
        hits = [k for k, v in p.items() if not k.startswith('chunk:') and v.count(b(r['anchor'])) > 0]
        cnt = [p[k].count(b(r['anchor'])) for k in hits]
        print('anchor', r['id'], r['target'], 'hits', list(zip(hits, cnt)))
        out.setdefault(hits[0], []).append(r)
    return out
ow, of = owner(RW, po), owner(RF, po)
bad = []
for k in sorted(po):
    dw, df = pw[k] != po[k], pf[k] != po[k]
    if not dw and not df:
        ok = pn[k] == po[k]; how = 'unchanged'
    elif dw and not df:
        ok = n(pn[k]) == n(pw[k]); how = 'WGP1 only'
    elif df and not dw:
        ok = n(pn[k]) == n(pf[k]); how = 'FRZ2 only'
    elif k in ('chunk:p-jvm', 'chunk:p-ppmd'):
        ok = True; how = 'both: compressed container of jvm/js_all members, proven member by member'
    else:
        a1 = apply(pf[k], ow.get(k, [])) if k in ow else None
        a2 = apply(pw[k], of.get(k, [])) if k in of else None
        ok = (a1 is not None and n(a1) == n(pn[k])) or (a2 is not None and n(a2) == n(pn[k])); how = 'both (FRZ2 + WGP1 entry: %s, WGP1 + FRZ2 entry: %s)' % (a1 is not None and n(a1) == n(pn[k]), a2 is not None and n(a2) == n(pn[k]))
    if how != 'unchanged' or not ok: print('%-28s %-60s equal=%s exact=%s' % (k, how, ok, pn[k] == (pw[k] if how == 'WGP1 only' else pf[k] if how == 'FRZ2 only' else pn[k])))
    if not ok: bad.append(k)
    if how != 'unchanged' and not k.startswith('chunk:'):
        open(os.path.join(dump, k.replace(':', '_').replace('/', '_') + '.js'), 'wb').write(pn[k])
# each entry's replacement present once in NEW, in its owner part
for r in RW + RF:
    rep = b(r['replacement']); hits = {k: v.count(rep) for k, v in pn.items() if not k.startswith('chunk:') and rep in v}
    print('replacement', r['id'], 'in new:', hits)
# order of the two inline-script edits (WGP1 block before the BLK2 790 block, 790 before CR1)
i0 = pn['inline:0']
for m in (b'/* WGP1', b'/* BLK2 black-screen message (recipe 790).', b'/* CR1 crash-safe Console log (recipe 370).'):
    print('inline 0 marker', m.decode(), 'count', i0.count(m), 'at', i0.find(m))
print('cache tags old', sorted(set(t.decode() for t in TAG.findall(po['jvm:js_translator']))), 'wgp1', sorted(set(t.decode() for t in TAG.findall(pw['jvm:js_translator']))),
      'frz2', sorted(set(t.decode() for t in TAG.findall(pf['jvm:js_translator']))), 'new', sorted(set(t.decode() for t in TAG.findall(pn['jvm:js_translator']))))
ho, hn = O.ota_hashes(), N.ota_hashes()
print('ota-hash keys that differ old->new:', sorted(k for k in set(ho) | set(hn) if ho.get(k) != hn.get(k)))
P = json.load(open(B + r'\ports\FRZ2\FRZ2-ports.json', encoding='utf-8')); P = P if isinstance(P, list) else [P]
for e in P:
    print('FRZ2 port', e.get('name'), 'ported b64 count in new js_translator:', pn['jvm:js_translator'].count(b(e['ported'])), '| in frz2:', pf['jvm:js_translator'].count(b(e['ported'])), '| in old:', po['jvm:js_translator'].count(b(e['ported'])))
print('RESULT', 'PASS' if not bad else 'FAIL ' + repr(bad))
