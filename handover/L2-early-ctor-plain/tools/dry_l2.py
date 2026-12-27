r"""L2 dry run (copy of L1 tools\dry_l1.py; appends L2\recipes last): B93-3's build (build93_3.py inputs: stock beta.93, its port order) with RECIPEDIR's files, then each
EXTRA dir's files, then L1\recipes. --dry-run, and --dump DUMPDIR to keep the patched scripts for the offline replay.
usage: python dry_l1.py RECIPEDIR DUMPDIR [EXTRA_RECIPE_DIR ...]"""
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B90 = H / 'B90-beta90'; T = B90 / 'tools'; B6 = H / 'B93-3'; L1 = H / 'L2-early-ctor-plain'
rdir, dump = Path(sys.argv[1]), sys.argv[2]
cmd = [sys.executable, str(T / 'reapply.py'), str(H / 'B8-b93' / 'build' / 'stock-b93-ota.html'), str(L1 / 'unused.html')]
for x in sorted(rdir.glob('*.json')): cmd += ['--recipes', str(x)]
for extra in sys.argv[3:] + [str(L1 / 'recipes')]:
    for x in sorted(Path(extra).glob('*.json')): cmd += ['--recipes', str(x)]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'),
        '--tag', os.environ.get('B90_TAG', 'L1-dry'), '--dry-run', '--dump', dump]
env = dict(os.environ, NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
sys.exit(subprocess.run(cmd, env=env).returncode)

