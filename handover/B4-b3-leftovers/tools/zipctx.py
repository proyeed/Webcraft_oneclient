"""Print the translator code around the zip-view anchor and the 'engine has no' message (read-only)."""
import os, re, sys
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
files = [os.path.join(d, f) for d, _, fs in os.walk(root) for f in fs]
print('\n'.join(f for f in files if f.endswith('.js'))[:2000])
tr = [f for f in files if 'translator' in f.lower() and f.endswith('.js')][0]
t = open(tr, encoding='utf-8', errors='replace').read()
a = 'if("object"==typeof n&&void 0!==n.__e&&null!==t._engine&&(t._engine.lacks(n,i+a.d),'
k = t.find(a); print('\n== anchor at', k); print(t[k - 1800:k + 900])
for m in re.finditer(r'lacks\(\w,\w\)\{', t): print('\n== lacks def'); print(t[m.start():m.start() + 900])
for m in re.finditer('engine has no', t): print('\n== has no'); print(t[m.start() - 700:m.start() + 300])
for m in re.finditer(r'allocFor\(\w\)\{', t): print('\n== allocFor def'); print(t[m.start():m.start() + 600])
