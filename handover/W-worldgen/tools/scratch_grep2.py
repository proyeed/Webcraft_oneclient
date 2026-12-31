import re, sys
s = open(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\js_translator.v29.js', encoding='utf-8').read()
for k in sys.argv[1:]:
    for m in list(re.finditer(re.escape(k), s))[:int(sys.argv[0] and 6)]:
        i = m.start(); print('=====', k, i); print(s[max(0, i - 1500):i + 1500])
