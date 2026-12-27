"""Find the nearest definition of a minified name before an offset in beta.70's js_translator.js (read-only copy).
usage: jsdef.py <name> <offset> [ctx]"""
import re, sys
X = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70\jvm\js_translator.js'
s = open(X, encoding='utf-8').read()
name, off = sys.argv[1], int(sys.argv[2]); ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 400
pats = [r'function %s\(' % re.escape(name), r'(?<![\w$.])%s=(?!=)' % re.escape(name)]
best = []
for p in pats:
    for m in re.finditer(p, s):
        best.append(m.start())
before = [x for x in best if x < off]
after = [x for x in best if x >= off]
for x in (before[-2:] + after[:1]):
    print('@%d (%+d): %s' % (x, x - off, s[x:x + ctx].replace('\n', ' ')))
