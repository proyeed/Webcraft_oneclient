"""build.py STOCK OUT [--dry-run]: B88 preview build (copied from P1). Recipes from ..\\recipes (name order = apply order), ports from ..\\ports
(folder name order), D's beta.70 GPU relocations. Copies only; no other task's files are written."""
import sys, os, subprocess
from pathlib import Path
P = Path(__file__).resolve().parent.parent
stock, out = sys.argv[1], sys.argv[2]
cmd = [sys.executable, str(P / 'tools' / 'reapply.py'), stock, out]
for x in sorted((P / 'recipes').glob('*.json')): cmd += ['--recipes', str(x)]
for d in sorted(p for p in (P / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--gpu', str(P / 'gpu-relocations.json'), '--tag', 'B88preview']
if '--dry-run' in sys.argv: cmd.append('--dry-run')
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
print(' '.join(cmd), flush=True)
sys.exit(subprocess.run(cmd, env=env).returncode)

