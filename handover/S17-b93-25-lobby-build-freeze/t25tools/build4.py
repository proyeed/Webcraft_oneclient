r'''P90-4 build4.py RECIPEDIR STOCK OUT: same as P90-3 build3.py (recipes RECIPEDIR in name order, B90 p1\ports in folder order, D's GPU
relocations) plus the P90-4 port folder (OneConfig Mixin_FramebufferRenderEvent -> web263RenderFrame).'''
import sys, os, subprocess
from pathlib import Path
B90 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90'); T = B90 / 'tools'
P4 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P90-4-b90-start\ports\P90-4')
rdir, stock, out = Path(sys.argv[1]), sys.argv[2], sys.argv[3]
cmd = [sys.executable, str(T / 'reapply.py'), stock, out]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(P4), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', os.environ.get('B90_TAG', 'P90-4')]
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
