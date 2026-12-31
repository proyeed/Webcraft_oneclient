# B33S copy of SRC3 build93_11s.py; only change: reapply path -> B33S\tools\reapply.py (= S35\tools\reapply.py).
r"""LO1 build5.py RECIPEDIR OUT [EXTRA_RECIPE_DIR ...]
b90-5 = b90-4 (P90-3 recipe set + B90 p1\ports + P90-4 port) with LO1's port folders FIRST, so their entries win over older
entries for the same original class (reapply keeps the first entry per original): LO1\ports\<sorted dirs>, then B90 p1\ports,
then P90-4's port. Extra recipe dirs (e.g. the in-world task's C2ME/pump recipes) are appended after RECIPEDIR's files.
Stock: B90-beta90\build\stock-b90-ota.html."""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B90 = H / 'B90-beta90'; T = B90 / 'tools'; LO1 = H / 'LO1-leftout-mixins'; B6 = H / 'B93-3'
rdir, out = Path(sys.argv[1]), sys.argv[2]
cmd = [sys.executable, str(H / 'B33S-b93-33-stage' / 'tools' / 'reapply.py'), os.environ['SRC3_STOCK'], out]  # B33S: S35's reapply.py copy (weave tag)  # SRC3: stock from env (stock-b93-190.html)
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for extra in sys.argv[3:]:
    for x in sorted(Path(extra).glob('*.json')): cmd += ['--recipes', str(x)]
for d in [x for x in os.environ.get('B93_FIRST_PORTS', '').split(';') if x]: cmd += ['--ports', d]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
for d in [x for x in os.environ.get('B93_EXTRA_PORTS', '').split(';') if x]: cmd += ['--ports', d]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'),
        '--tag', os.environ.get('B90_TAG', 'B93-3')]
print(' '.join(cmd[2:4]), len(cmd), 'args', flush=True)
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)





