import re, sys, os
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W'
files = [os.path.join(W, 'js_translator.v29.js')] + [os.path.join(W, 'patched-js', f) for f in ('js_bridge.js', 'runtime.js', 'js_boot_main.js')]
for k in sys.argv[1:]:
    for f in files:
        s = open(f, encoding='utf-8', errors='replace').read()
        idx = [m.start() for m in re.finditer(k, s)]
        print(os.path.basename(f), k, len(idx))
        for i in idx[:3]: print('     ', repr(s[max(0, i - 250):i + 250]))
