import zipfile, glob, re
for m in ['zfastnoise', 'zfastsurface', 'zmatcomp']:
    z = zipfile.ZipFile(glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\%s*.jar' % m)[0])
    n = [x for x in z.namelist() if x.endswith('.ct')]
    print('==', m, n); print(z.read(n[0]).decode()[:3000] if n else '')
s = open(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\js_translator.v29.js', encoding='utf-8').read()
for k in ['accessWidener', 'classTweaker', 'accessible ']:
    idx = [m.start() for m in re.finditer(k, s)]
    print(k, len(idx))
    for i in idx[:2]: print('   ', repr(s[max(0, i - 300):i + 300]))
