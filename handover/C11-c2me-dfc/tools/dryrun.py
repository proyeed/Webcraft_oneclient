"""C11 static check: B8's build8.py inputs (b93-1: stock beta.93, B8 recipes / recipesL, B8 ports, B90 p1 ports, P90-4) plus
ports-c11 FIRST, through B90's reapply.py --dry-run. Nothing is written (no preview is built).
Usage: python dryrun.py [L]   (L = the -lithium recipe set)"""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'); B90 = H / 'B90-beta90'; B8 = H / 'B8-b93'
C11 = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c11')
rdir = B8 / ('recipesL' if sys.argv[1:] == ['L'] else 'recipes')
cmd = [sys.executable, str(B90 / 'tools' / 'reapply.py'), str(B8 / 'build' / 'stock-b93-ota.html'), str(H / 'C11-c2me-dfc' / 'dryrun-not-written.html')]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
cmd += ['--ports', str(C11)]
for d in sorted(p for p in (B8 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', 'C11-dry', '--dry-run']
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
