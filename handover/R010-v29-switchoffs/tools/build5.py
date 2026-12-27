r"""R010 build5.py RECIPEDIR OUT  -- LO1's build5.py with R010's own port folder (R010\ports) put FIRST,
so R010 entries win over older entries for the same original class. Everything else as LO1's b90-5b:
LO1\ports\<sorted dirs>, B90 p1\ports, P90-4 port. Stock: B90-beta90\build\stock-b90-ota.html. Reads LO1 files only."""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B90 = H / 'B90-beta90'; T = B90 / 'tools'; LO1 = H / 'LO1-leftout-mixins'; R = H / 'R010-v29-switchoffs'
rdir, out = Path(sys.argv[1]), sys.argv[2]
cmd = [sys.executable, str(T / 'reapply.py'), str(B90 / 'build' / 'stock-b90-ota.html'), out]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for extra in sys.argv[3:]:
    for x in sorted(Path(extra).glob('*.json')): cmd += ['--recipes', str(x)]
if any((R / 'ports').glob('*.json')) and not os.environ.get('R010_NOPORTS'):
    skip = [s for s in os.environ.get('R010_SKIP', '').split(';') if s]  # DIAGNOSTIC builds only: leave out R010 entries
    pdir = R / 'ports'
    if skip:
        import shutil
        pdir = R / 'work' / ('ports-' + os.environ.get('B90_TAG', 'diag')); shutil.rmtree(pdir, ignore_errors=True); pdir.mkdir(parents=True)
        for f in (R / 'ports').glob('*.json'):
            if not any(s in f.name for s in skip): shutil.copy(f, pdir / f.name)
    cmd += ['--ports', str(pdir)]
for d in sorted(p for p in (LO1 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'),
        '--tag', os.environ.get('B90_TAG', 'R010')]
print(' '.join(cmd[2:4]), len(cmd), 'args', flush=True)
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)
