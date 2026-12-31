"""Find engine classes whose bytecode references a member (javap -c over engine-classes, read-only).
Usage: callers.py <substring> [package prefix ...]"""
import os, sys, subprocess
E = r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
needle = sys.argv[1]; prefs = sys.argv[2:] or ['com/mojang/renderpearl', 'port/com/mojang/renderpearl', 'com/mojang/blaze3d', 'port/com/mojang/blaze3d']
files = []
for p in prefs:
    root = os.path.join('\\\\?\\' + E, *p.split('/'))
    for d, _, fs in os.walk(root):
        files += [os.path.join(d, f) for f in fs if f.endswith('.class')]
for i in range(0, len(files), 60):
    chunk = files[i:i + 60]
    out = subprocess.run(['javap', '-c', '-p', *[c.replace('\\\\?\\', '') for c in chunk]], capture_output=True, text=True, errors='replace').stdout
    cur = None; meth = None
    for line in out.splitlines():
        if line.startswith(('public ', 'final ', 'class ', 'abstract ', 'interface ')) and '{' in line: cur = line; continue
        if line.startswith('  ') and not line.startswith('   ') and '(' in line: meth = line.strip()
        if needle in line: print(cur.split('{')[0].strip()[:120], '|', (meth or '')[:140], '|', line.strip()[:200])
