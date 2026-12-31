import re
s = open(r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-W\js_translator.v29.js', encoding='utf-8').read()
i0 = s.index('let Bl="Reload to start this mod"')
print(s[i0 - 2500:i0 + 200])
for m in re.finditer(r'[^\w$]Bl[^\w$]', s):
    i = m.start()
    if abs(i - i0) < 50: continue
    print('-----', i); print(s[max(0, i - 400):i + 300])
