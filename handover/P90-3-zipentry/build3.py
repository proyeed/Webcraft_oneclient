r"""P90-3 build3.py RECIPEDIR STOCK OUT [--dry-run]: recipes RECIPEDIR (name order), ports B90 p1\ports (folder order), D's GPU relocations (same as B90 p1\build.py)."""
import sys, os, subprocess
from pathlib import Path
B90 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90'); T = B90 / 'tools'
rdir, stock, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
cmd = [sys.executable, str(T / 'reapply.py'), stock, out]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--gpu', str(B90 / 'gpu-relocations.json'), '--tag', os.environ.get('B90_TAG', 'P90-3')]
if '--dry-run' in sys.argv: cmd.append('--dry-run')
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
