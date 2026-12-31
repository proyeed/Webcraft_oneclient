"""Search v30's dumped scripts for patterns, printing context (read-only). Usage: jsfind.py <regex> [ctx] [max]"""
import os, re, sys
root = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\b3-v30a'
pat = re.compile(sys.argv[1]); ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 200; mx = int(sys.argv[3]) if len(sys.argv) > 3 else 6
for f in sorted(os.listdir(root)):
    t = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
    ms = list(pat.finditer(t))
    if not ms: continue
    print(f'##### {f}: {len(ms)}')
    for m in ms[:mx]:
        print('  ...', t[max(0, m.start() - ctx):m.end() + ctx].replace('\n', ' '))
