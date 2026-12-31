import os, shutil
U = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-upstream'
A = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-A'
print('exists', os.path.exists(A))
os.makedirs(A, exist_ok=True)
keep = {'js_all-original.bin', 'boot-slot5.bin', 'patched-boot-slot5.bin', 'engine-mixins-asm.jar',
        'unpack-engine-tool.js', 'engine-classes.wcp', 'js_translator.v29.js', 'kiro-pp.json', 'kiro-all.json',
        'PortDisableMixin.java', 'PortPolyPlusQuickPlay.java'}
for f in os.listdir(U):
    fp = os.path.join(U, f)
    if os.path.isfile(fp) and (f.endswith(('.py', '.cjs')) or f in keep):
        shutil.copy2(fp, os.path.join(A, f))
for d in ['original-js', 'patched-js']:
    if not os.path.exists(os.path.join(A, d)):
        shutil.copytree(os.path.join(U, d), os.path.join(A, d))
shutil.copy2(os.path.join(U, 'js_translator.v29.js'), os.path.join(A, 'patched-js', 'js_translator.js'))
p = os.path.join(A, 'repack.py')
s = open(p, encoding='utf-8').read()
old = "source=root/'webcraft-26.3.3-beta.54.html'"
assert old in s
s = s.replace(old, "source=Path(r'" + U + "')/'webcraft-26.3.3-beta.54.html'")
open(p, 'w', encoding='utf-8').write(s)
print(os.listdir(os.path.join(A, 'patched-js')))
print(os.listdir(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\awt-shim'))
