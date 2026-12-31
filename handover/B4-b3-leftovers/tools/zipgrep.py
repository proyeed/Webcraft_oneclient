"""Find what the v30 scripts say about the engine's ZipFile (read-only)."""
import os, re
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
pats = [r'java[/.]util[/.]zip[/.]ZipFile', r'ZipFile']
for f in sorted(os.listdir(root)):
    t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
    hits = [m.start() for m in re.finditer(pats[0], t)]
    if not hits: continue
    print(f'\n##### {f}: {len(hits)} hits')
    for k in hits[:25]:
        print('  ...', t[max(0, k - 160):k + 220].replace('\n', ' '))
