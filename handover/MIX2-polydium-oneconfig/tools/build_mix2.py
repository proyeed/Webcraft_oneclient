r"""MIX2 build_mix2.py RECIPEDIR OUT [EXTRA_RECIPE_DIR ...]
= B93-11\tools\build93_11.py (the b93-15 build line) with MIX2-polydium-oneconfig\ports passed FIRST, so its 6 entries win over
C6-polydium-relocated.final-0416.json #6/#7/#61/#75/#78 (reapply keeps the first entry per original class)."""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B90 = H / 'B90-beta90'; T = B90 / 'tools'; B6 = H / 'B93-3'
rdir, out = Path(sys.argv[1]), sys.argv[2]
cmd = [sys.executable, str(T / 'reapply.py'), str(H / 'B8-b93' / 'build' / 'stock-b93-ota.html'), out]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for extra in sys.argv[3:]:
    for x in sorted(Path(extra).glob('*.json')): cmd += ['--recipes', str(x)]
cmd += ['--ports', str(H / 'MIX2-polydium-oneconfig' / 'ports')]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
for d in [x for x in os.environ.get('B93_EXTRA_PORTS', '').split(';') if x]: cmd += ['--ports', d]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'),
        '--tag', os.environ.get('B90_TAG', 'MIX2')]
print(' '.join(cmd[2:4]), len(cmd), 'args', flush=True)
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
