"""Show the mod loader's mixin bookkeeping (mixinsTargeting, applied, targets) in v30's scripts (read-only)."""
import os, re
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
for f in sorted(os.listdir(root)):
    t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
    for pat in [r'mixinsTargeting', r'prunedCompat']:
        for m in list(re.finditer(pat, t))[:4]:
            print(f'\n## {f} {pat} @{m.start()}:', t[max(0, m.start() - 300):m.start() + 500].replace('\n', ' '))
