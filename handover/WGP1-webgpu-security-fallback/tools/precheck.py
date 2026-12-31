"""WGP1 offline precheck: apply recipe 800 to the b93-36s dumps (translator + inline 0), anchors exactly once,
write the patched copies to src\\pre\\ for node --check. usage: precheck.py <dumpdir>"""
import json, os, sys
W = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\WGP1-webgpu-security-fallback'
d = sys.argv[1]
recs = json.load(open(os.path.join(W, 'recipes', '800-WGP1-webgpu-security-fallback.json'), encoding='utf-8'))
files = {'jvm:js_translator.js': 'jvm_js_translator.js', 'inline:webcraft-auth-vault-v1': 'inline0.js'}
out = os.path.join(W, 'src', 'pre'); os.makedirs(out, exist_ok=True)
for r in recs:
    fn = files[r['target']]; t = open(os.path.join(d, fn), encoding='utf-8').read()
    n = t.count(r['anchor']); print(r['id'], fn, 'anchor hits', n)
    assert n == 1
    t2 = t.replace(r['anchor'], r['replacement'], 1)
    open(os.path.join(out, fn), 'w', encoding='utf-8', newline='').write(t2)
    # the cut block alone, for its own syntax check
    blk = r['replacement'][:-len(r['anchor'])] if r['replacement'].endswith(r['anchor']) else None
    if blk: open(os.path.join(out, r['id'] + '.js'), 'w', encoding='utf-8').write(blk)
print('ok')
