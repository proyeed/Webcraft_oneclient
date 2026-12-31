"""apply.py <outdir> <recipe.json>... : apply recipes (anchor x1 each) to src\\base jvm_js_translator.js / jvm_js_bridge.js, write to <outdir>."""
import sys, os, json
S = os.path.join(os.path.dirname(__file__), '..')
F = {'jvm:js_translator.js': 'jvm_js_translator.js', 'jvm:js_bridge.js': 'jvm_js_bridge.js'}
src = {k: open(os.path.join(S, 'src', 'base', v), encoding='utf-8', newline='').read() for k, v in F.items()}
for r in sys.argv[2:]:
    for e in json.load(open(r, encoding='utf-8')):
        t = src[e['target']]; n = t.count(e['anchor'])
        assert n == 1, (e['id'], n)
        src[e['target']] = t.replace(e['anchor'], e['replacement'], 1)
        print('ok', e['id'], 'x1')
os.makedirs(sys.argv[1], exist_ok=True)
for k, v in F.items(): open(os.path.join(sys.argv[1], v), 'w', encoding='utf-8', newline='').write(src[k])

