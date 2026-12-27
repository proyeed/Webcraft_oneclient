r"""C10: reapply --dry-run of b90-6's exact input set (B6 build6.py order) with C10's port folder in FRONT, so the C10
GlSubData entry wins over C6 final's entry for the same original class. Writes nothing."""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B90 = H / 'B90-beta90'; T = B90 / 'tools'; B6 = H / 'B6-b90-6'
C10P = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-C\ports-c10-b90')
out = str(H / 'C10-sky-only' / 'work' / 'dry-b90-6-c10.html')
cmd = [sys.executable, str(T / 'reapply.py'), str(B90 / 'build' / 'stock-b90-ota.html'), out, '--dry-run']
for x in sorted((B6 / 'recipes6').glob('*.json')): cmd += ['--recipes', str(x)]
cmd += ['--ports', str(C10P)]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', 'C10-dry']
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
