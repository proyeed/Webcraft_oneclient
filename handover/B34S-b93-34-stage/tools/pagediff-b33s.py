"""B33S: B32's pagediff.py extended to the targets B33S's recipes use (jvm translator/bridge, js_all members, inline
scripts) and to port-table changes. OLD + recipes (anchor x1 each, in build order) must equal NEW apart from the cache tag
(wc-<10 hex>) and the port table, whose entries are compared by original/ported/name.
usage: pagediff-b33s.py OLD.html NEW.html <dumpdir|-> recipe.json..."""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html

old_p, new_p, dump = sys.argv[1:4]; recipes = sys.argv[4:]
A, B = Html(old_p), Html(new_p)
TAG = re.compile(r'wc-[0-9a-f]{10}')
PB = re.compile(r'const webcraftGpuRelocations=(.*?);const webcraftSourcePorts=(\[.*?\]);const webcraftSourcePortsByLength=', re.S)

print('chunks old', len(A.spans), 'new', len(B.spans), 'same ids', sorted(A.spans) == sorted(B.spans))
print('chunks whose body differs:', [c for c in sorted(set(A.spans) | set(B.spans)) if c not in A.spans or c not in B.spans or A.body(c) != B.body(c)])
print('inline scripts', len(A.inline), len(B.inline), 'differ:', [i for i in range(min(len(A.inline), len(B.inline))) if A.inline_body(i) != B.inline_body(i)])
ha, hb = A.ota_hashes(), B.ota_hashes()
print('ota-hash keys that differ:', sorted(k for k in set(ha) | set(hb) if ha.get(k) != hb.get(k)))
ja, jb = A.jvm_members(), B.jvm_members(); aa, ab = A.js_all_members(), B.js_all_members()
print('jvm members', len(ja), len(jb), 'differ:', sorted(k for k in set(ja) | set(jb) if ja.get(k) != jb.get(k)))
print('js_all members', len(aa), len(ab), 'differ:', sorted(k for k in set(aa) | set(ab) if aa.get(k) != ab.get(k)))

def get(H, t, jv, js):
    kind, _, name = t.partition(':')
    if kind == 'jvm': return jv[name[:-3]]
    if kind == 'js_all': return js[name[:-3]]
    if kind == 'inline':
        idx = [i for i in range(len(H.inline)) if name.encode() in H.inline_body(i)]
        assert len(idx) == 1, (t, idx); return H.inline_body(idx[0])
    raise RuntimeError('target not handled: ' + t)

src = {}; n = 0
for r in recipes:
    for e in json.load(open(r, encoding='utf-8')):
        t = e['target']
        if t not in src: src[t] = get(A, t, ja, aa).decode('utf-8')
        c = src[t].count(e['anchor']); assert c == 1, (e['id'], c)
        src[t] = src[t].replace(e['anchor'], e['replacement'], 1); n += 1
print('recipe entries applied to old (x1 each):', n)
for t in sorted(set(src) | {'jvm:js_translator.js', 'jvm:js_bridge.js'}):
    exp = src.get(t) or get(A, t, ja, aa).decode('utf-8'); got = get(B, t, jb, ab).decode('utf-8')
    pe, pg = PB.search(exp), PB.search(got)
    note = ''
    if pe and pg:
        po = {x['original']: x for x in json.loads(pe.group(2))}; pn = {x['original']: x for x in json.loads(pg.group(2))}
        added = [pn[k]['name'] for k in pn if k not in po]; removed = [po[k]['name'] for k in po if k not in pn]
        changed = [(po[k]['name'], pn[k]['name']) for k in pn if k in po and (po[k]['ported'] != pn[k]['ported'] or po[k]['name'] != pn[k]['name'])]
        note = ' | ports old %d new %d, gpu same %s | added %s | removed %s | changed %s' % (len(po), len(pn), pe.group(1) == pg.group(1), added, removed, changed)
        exp = exp[:pe.start(2)] + '[PORTS]' + exp[pe.end(2):]; got = got[:pg.start(2)] + '[PORTS]' + got[pg.end(2):]
    print(t, '| old+recipes == new after cache-tag and port-table normalisation:', TAG.sub('wc-T', exp) == TAG.sub('wc-T', got),
          '| tags old', sorted(set(TAG.findall(exp))), 'new', sorted(set(TAG.findall(got))) + [note][0:0], note)
if dump != '-':
    os.makedirs(dump, exist_ok=True)
    for k in ('js_translator', 'js_bridge'): open(os.path.join(dump, 'jvm_' + k + '.js'), 'wb').write(jb[k])
    open(os.path.join(dump, 'js_all_js_simd_kernels.js'), 'wb').write(ab['js_simd_kernels'])
    idx = [i for i in range(len(B.inline)) if b'webcraft-auth-vault-v1' in B.inline_body(i)]
    open(os.path.join(dump, 'inline_auth_vault.js'), 'wb').write(B.inline_body(idx[0]))
