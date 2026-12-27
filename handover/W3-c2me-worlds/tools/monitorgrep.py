"""Show every use of _monitorLocks / _monitorOwner in beta.70's js_translator.js (read-only copy), with context."""
import re, sys
X = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70\jvm\js_translator.js'
s = open(X, encoding='utf-8').read()
pat = sys.argv[1] if len(sys.argv) > 1 else r'_monitorLocks|_monitorOwner|monitorEnter|monitorExit'
ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 300
last = -10**9
for m in re.finditer(pat, s):
    if m.start() - last < ctx: continue
    last = m.start()
    print('@%d: %s\n' % (m.start(), s[max(0, m.start() - ctx):m.start() + ctx]))
