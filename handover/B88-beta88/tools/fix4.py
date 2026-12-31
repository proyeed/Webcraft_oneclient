"""fix4.py: rebuild the 4 recipes that fail on beta.88 (same 4 failed on beta.84 in P1's dry run).
Writes only B88-beta88\\recipes. Sources: U1's beta.84 re-anchors (handover\\U1-beta84-source\\recipes), checked here on beta.88."""
import json, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); H = os.path.dirname(B)
R = os.path.join(B, 'recipes')
def load(p): return json.load(open(p, encoding='utf-8'))
def save(p, d): json.dump(d, open(p, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
def u1(f, i): return next(r for r in load(os.path.join(H, 'U1-beta84-source', 'recipes', f)) if r['id'] == i)
# 1+2: 010. boot-defer-teavm-load is done upstream (6e790a5 #104, beta.71: TeaVM.wasmGC.load now runs after the asset globals
# are published; on beta.88 the asset index is set at offset 58656 and the single load call is at 59267 of js_boot_main.js).
# boot-asset-snapshot keeps its snapshot; its P1 form also carried the deferred load, which upstream now does itself.
p = os.path.join(R, '01__010-v29-hooks-C.json'); d = load(p); out = []
for r in d:
    if r['id'] == 'boot-defer-teavm-load': continue
    if r['id'] == 'boot-asset-snapshot': r = u1('010-D-v29-hooks.json', 'boot-asset-snapshot')
    out.append(r)
save(p, out)
# 3: C2 ctor wrap: same replacement, anchor without the leading "return " (upstream #123/#113 put Tl(...)/El(...) before it).
p = os.path.join(R, '03__040-ctor-wrapop.json'); d = load(p)
for k, r in enumerate(d):
    if r['id'] == 'c2-ctor-wrapop-4':
        n = u1('041-C2-ctor-wrapop.json', 'c2-ctor-wrapop-4')
        assert n['replacement'] == r['replacement'][len('return '):], 'replacement differs'
        d[k] = n
save(p, d)
# 4: A2 071 = U1's re-anchored 070 (unique anchor, binds for Qa/Ie/Mt/Tt/Pu/Vo/q) + 071's BufferBuilderAccessor exclusion.
p = os.path.join(R, '11__071-A2-plugin-accessors-hold-keptmesh.json'); d = load(p)
for k, r in enumerate(d):
    if r['id'] == 'A2-plugin-accessors-hold-keptmesh':
        n = dict(u1('070-A2-plugin-mixins-targeting.json', 'A2-plugin-mixins-targeting'))
        old = 'l.indexOf(__ce.value)<0){'
        assert n['replacement'].count(old) == 1
        n['replacement'] = n['replacement'].replace(old, 'l.indexOf(__ce.value)<0&&"render.BufferBuilderAccessor"!==__ce.value){')
        # the inserted plugin block must equal 071's
        ins = lambda s: s[s.index('if("string"==typeof n.plugin'):s.index('catch(__e){}')]
        assert ins(n['replacement']) == ins(r['replacement']), 'plugin block differs'
        n['id'] = 'A2-plugin-accessors-hold-keptmesh'
        d[k] = n
save(p, d)
print('fix4 ok')
