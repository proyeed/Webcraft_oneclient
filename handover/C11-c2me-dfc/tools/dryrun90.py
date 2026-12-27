"""C11 beta.90 check (C9 dryrun.py + ports-c11 first): B6's build6.py inputs (b90-6 recipes6 + port roots) plus ports-c9-b90, through B90's reapply.py --dry-run.
Nothing is written (no preview is built). Usage: python dryrun.py [L] (L = the -lithium recipe set)."""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'); B90 = H / 'B90-beta90'; B6 = H / 'B6-b90-6'
C11 = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c11')
C9 = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c9-b90')
rdir = B6 / ('recipes6L' if sys.argv[1:] == ['L'] else 'recipes6')
cmd = [sys.executable, str(B90 / 'tools' / 'reapply.py'), str(B90 / 'build' / 'stock-b90-ota.html'), str(H / 'C11-c2me-dfc' / 'dryrun90-not-written.html')]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
cmd += ['--ports', str(C11), '--ports', str(C9)]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', 'C11-dry90', '--dry-run']
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
