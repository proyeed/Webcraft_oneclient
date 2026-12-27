"""C12 static check: the full recipe set and port roots of a build, with C12's recipe IN PLACE OF
40__U1-090-W3-java-lang-foreign.json and C12's port folder placed before C9's (so C12's ISimplexNoiseSampler wins
over C9's), through B90's reapply.py --dry-run. Nothing is written (no preview is built).
usage: python dryrun.py b90|b90L|b93|b93L"""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'); B90 = H / 'B90-beta90'; C12 = H / 'C12-c2me-natives'
P12 = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c12')
OLD = '40__U1-090-W3-java-lang-foreign.json'
which = sys.argv[1]
if which.startswith('b90'):
    stock = B90 / 'build' / 'stock-b90-ota.html'; rdir = H / 'B6-b90-6' / ('recipes6L' if which.endswith('L') else 'recipes6')
    roots = [H / 'B6-b90-6' / 'ports']; c9 = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c9-b90')
else:
    stock = H / 'B8-b93' / 'build' / 'stock-b93-ota.html'; rdir = H / 'B8-b93' / ('recipesL' if which.endswith('L') else 'recipes')
    roots = [H / 'B8-b93' / 'ports']; c9 = None  # B8's ports already hold C9 as 04-c9
recipes = [x for x in sorted(rdir.glob('*.json')) if x.name != OLD] + sorted((C12 / 'recipes').glob('*.json'))
recipes.sort(key=lambda p: p.name)
cmd = [sys.executable, str(B90 / 'tools' / 'reapply.py'), str(stock), str(C12 / 'dryrun-not-written.html')]
for x in recipes: cmd += ['--recipes', str(x)]
dirs = []
for r in roots: dirs += sorted(p for p in r.iterdir() if p.is_dir() and any(p.glob('*.json')))
# C12 before C9 (and before every other folder; no other folder carries these classes, see clash check)
cmd += ['--ports', str(P12)]
if c9: cmd += ['--ports', str(c9)]
for d in dirs: cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', 'C12-dry', '--dry-run']
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
