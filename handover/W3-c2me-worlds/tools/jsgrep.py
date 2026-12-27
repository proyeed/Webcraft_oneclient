"""Grep beta.70's extracted JS (read-only, task D's x-b70) or any file. usage: jsgrep.py <file key|path> <ctx> <pattern>...
file key: tr = jvm/js_translator.js, br = jvm/js_bridge.js, rt = js_all/runtime.js, or a js_all name."""
import sys, re, os
X = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70'
keys = {'tr': 'jvm\\js_translator.js', 'br': 'jvm\\js_bridge.js', 'rt': 'js_all\\runtime.js'}
k = sys.argv[1]
p = os.path.join(X, keys[k]) if k in keys else (os.path.join(X, 'js_all', k) if not os.path.isabs(k) else k)
s = open(p, encoding='utf-8', errors='replace').read()
if sys.argv[2] == 'slice':
    a, b = int(sys.argv[3]), int(sys.argv[4]); print(s[a:b]); sys.exit(0)
ctx = int(sys.argv[2])
for pat in sys.argv[3:]:
    ms = [m.start() for m in re.finditer(pat, s)]
    print('==', pat, len(ms))
    for i in ms[:int(os.environ.get('MAX', '8'))]:
        print('  @%d: %s' % (i, s[max(0, i - ctx):i + ctx].replace('\n', ' ')))
