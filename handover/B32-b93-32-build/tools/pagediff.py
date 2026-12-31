"""B31: diff a new page against an old page, chunk by chunk and member by member.
The old page's js_translator.js / js_bridge.js get the given recipes applied (anchor x1 each, in order);
the result must equal the new page's, apart from the build cache tag (wc-<10 hex>).
Optionally writes the new page's translator and bridge to <dumpdir>.
usage: pagediff.py OLD.html NEW.html <dumpdir|-> recipe.json...
"""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html

old_p, new_p, dump = sys.argv[1:4]; recipes = sys.argv[4:]
A, B = Html(old_p), Html(new_p)
TAG = re.compile(rb'wc-[0-9a-f]{10}')

print('chunks old', len(A.spans), 'new', len(B.spans), 'same ids', sorted(A.spans) == sorted(B.spans))
diff_chunks = [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)]
print('chunks whose body differs:', diff_chunks)
print('inline scripts', len(A.inline), len(B.inline), 'differ:', [i for i in range(min(len(A.inline), len(B.inline))) if A.inline_body(i) != B.inline_body(i)])
ha, hb = A.ota_hashes(), B.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k)))

ja, jb = A.jvm_members(), B.jvm_members()
print('jvm members', len(ja), len(jb), 'differ:', sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k)))
aa, ab = A.js_all_members(), B.js_all_members()
print('js_all members', len(aa), len(ab), 'differ:', sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k)))

src = {k: ja[k[:-3]].decode('utf-8') for k in ('js_translator.js', 'js_bridge.js')}
n = 0
for r in recipes:
    for e in json.load(open(r, encoding='utf-8')):
        t = e['target'].split(':', 1)[1]; c = src[t].count(e['anchor'])
        assert c == 1, (e['id'], c)
        src[t] = src[t].replace(e['anchor'], e['replacement'], 1); n += 1
print('recipe entries applied to old (x1 each):', n)
for k in ('js_translator.js', 'js_bridge.js'):
    exp, got = src[k].encode('utf-8'), jb[k[:-3]]
    tags = sorted(set(TAG.findall(exp)) ^ set(TAG.findall(got)))
    print(k, 'old+recipes == new:', exp == got, '| equal after cache-tag normalisation:', TAG.sub(b'wc-T', exp) == TAG.sub(b'wc-T', got), '| tags differing:', [t.decode() for t in tags])
    if dump != '-':
        os.makedirs(dump, exist_ok=True); open(os.path.join(dump, 'jvm_' + k), 'wb').write(got)
