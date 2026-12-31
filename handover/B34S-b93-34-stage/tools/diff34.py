"""B34S: page diff b93-33s -> b93-34s. Based on pagediff-b33s.py (B33S). Expected change set, nothing else:
  1. CMP2 650a/650b replacement text -> CMP3 650a-v2/650b-v2 replacement text (same anchors; swap done on the old text)
  2. NET4 740 a-p applied to old (anchor x1 each, in file order)
  3. port table: exactly 2 entries changed (FB3 particle_core -> RULE1, B4 polytone -> RULE1), 0 added, 0 removed
  4. cache tag (wc-<10 hex>)
Also dumps translator, bridge, kernels and vault of NEW into <dumpdir> for node --check and the harness reruns.
usage: diff34.py OLD.html NEW.html <dumpdir>"""
import sys, re, json, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
R650_OLD = H + r'\SPL1-b93-33-splits\inputs\r650\650-CMP2-inert-plugin-callbacks.json'
R650_NEW = H + r'\B34S-b93-34-stage\inputs\r650\650v2-CMP3-inert-plugin-callbacks.json'
R740 = H + r'\B34S-b93-34-stage\inputs\r740\740-NET4-gate-async-futures.json'
RULE1 = H + r'\B34S-b93-34-stage\inputs\ports\RULE1\RULE1-ports.json'
old_p, new_p, dump = sys.argv[1:4]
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
print('boot slots differ:', [i for i, (a, b) in enumerate(zip(A.boot_slots(), B.boot_slots())) if a != b])

exp = ja['js_translator'].decode('utf-8'); got = jb['js_translator'].decode('utf-8')
ro = json.load(open(R650_OLD, encoding='utf-8')); rn = json.load(open(R650_NEW, encoding='utf-8'))
for o, n in zip(ro, rn):
    assert o['anchor'] == n['anchor'] and o['target'] == n['target'] == 'jvm:js_translator.js'
    c = exp.count(o['replacement']); print('swap', o['id'], '->', n['id'], '| old text in old x', c, '| same replacement', o['replacement'] == n['replacement'])
    assert c == 1; exp = exp.replace(o['replacement'], n['replacement'], 1)
print('CMP2 650a text left in new x', got.count(ro[0]['replacement']), '| CMP3 650a-v2 text in new x', got.count(rn[0]['replacement']))
n740 = 0
for e in json.load(open(R740, encoding='utf-8')):
    assert e['target'] == 'jvm:js_translator.js', e['target']
    c = exp.count(e['anchor']); assert c == 1, (e['id'], c)
    exp = exp.replace(e['anchor'], e['replacement'], 1); n740 += 1
print('740 entries applied to old (x1 each):', n740, '| NET3 730 ids in new:', len(re.findall(r'NET3-730', got)))
pe, pg = PB.search(exp), PB.search(got)
po = {x['original']: x for x in json.loads(pe.group(2))}; pn = {x['original']: x for x in json.loads(pg.group(2))}
rule1 = {x['original']: x for x in json.load(open(RULE1, encoding='utf-8'))}
added = [k for k in pn if k not in po]; removed = [k for k in po if k not in pn]
changed = [k for k in pn if k in po and po[k] != pn[k]]
print('ports old %d new %d | gpu same %s | added %d | removed %d | changed %d' % (len(po), len(pn), pe.group(1) == pg.group(1), len(added), len(removed), len(changed)))
for k in changed:
    print('  changed:', po[k]['name'][:70], '->', pn[k]['name'][:70], '| new == RULE1 entry:', k in rule1 and all(pn[k].get(f) == rule1[k].get(f) for f in ('original', 'ported', 'name')))
print('changed set == RULE1 originals:', sorted(changed) == sorted(rule1))
x = exp[:pe.start(2)] + '[PORTS]' + exp[pe.end(2):]; y = got[:pg.start(2)] + '[PORTS]' + got[pg.end(2):]
print('translator: old + (650 swap, 740, ports) == new after cache-tag normalisation:', TAG.sub('wc-T', x) == TAG.sub('wc-T', y),
      '| tags old', sorted(set(TAG.findall(exp))), 'new', sorted(set(TAG.findall(got))))
print('bridge equal:', ja['js_bridge'] == jb['js_bridge'])
os.makedirs(dump, exist_ok=True)
for k in ('js_translator', 'js_bridge'): open(os.path.join(dump, 'jvm_' + k + '.js'), 'wb').write(jb[k])
open(os.path.join(dump, 'js_all_js_simd_kernels.js'), 'wb').write(ab['js_simd_kernels'])
idx = [i for i in range(len(B.inline)) if b'webcraft-auth-vault-v1' in B.inline_body(i)]
open(os.path.join(dump, 'inline_auth_vault.js'), 'wb').write(B.inline_body(idx[0]))
print('dumped to', dump)
