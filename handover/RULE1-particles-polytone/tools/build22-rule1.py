# RULE1 copy of B33S build22-b33s.py: only change = RULE1\ports first in B93_FIRST_PORTS (wins over FB3's particle_core and B4's polytone entries).
# B33S copy of SRC3 build22.py: tag mode weave (S35), ports PX1+FB2 first, INJ1/FB3/FB4 extra, B33S build93_11s copy.
"""SRC3 copy of CR1 build21.py: same lines, output b93-22, stock from SRC3_STOCK. CR1: b93-21 build lines = b93-20's (B93-20 HANDOVER section 3) + PP2-polyplus-login\\recipes + CR1-lobby-crash\\recipes.
usage: python build21.py plain|lithium [--verify-b93-20]
--verify-b93-20 only compares the recipe ids of b93-20's lines with B93-20\\p20(L)\\build.log; nothing is built."""
import sys, os, json, re, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
kind = sys.argv[1]; verify = '--verify-b93-20' in sys.argv
COMMON_A = ['S7-b93-startup']
PLAIN_B = ['S8-b93-one-reload', 'L2-early-ctor-plain']
LITH_B = ['L1-lithium-blockinfo', 'S8-b93-one-reload']
REST = ['L3-b93-6', 'S9-b93-join-reload', 'B93-7', 'S10-countdown', 'B93-9-alttab', 'B93-10-lobby-render',
        'P1-pruned-injectors', 'B93-12-lobby-avatar', 'NET1-polyplus-connection', 'B93-13', 'S11-startup-freezes',
        'S13-long-calls', 'S14-compile-cache', 'B93-15', 'B93-16-squish', 'B93-19-gpudiag', 'B93-20',
        'OPT1-empty-options', 'MSA1-microsoft-login', 'MIX2-polydium-oneconfig']
NEW = ['PP2-polyplus-login', 'CR1-lobby-crash', 'OPT2-options-still-empty', 'RLD1-false-webgpu-reload', 'FRZ1-msdf-glyph-sdf']  # SRC3: conductor 5:34/5:5x PM adds
base = 'B93-3\\recipes' if kind == 'plain' else 'B93-3\\recipesL'
dirs = COMMON_A + (PLAIN_B if kind == 'plain' else LITH_B) + REST + ([] if verify else NEW)
extra = [str(H / d / 'recipes') for d in dirs] + [p for p in os.environ.get('SRC3_EXTRA_DIRS', '').split(';') if p]  # SRC3: b93-23 adds SRC3\recipes
for d in extra:
    assert Path(d).is_dir(), d
if verify:
    ids = []
    for f in sorted((H / base).glob('*.json')): ids += [r['id'] for r in json.load(open(f, encoding='utf-8'))]
    for d in extra:
        for f in sorted(Path(d).glob('*.json')): ids += [r['id'] for r in json.load(open(f, encoding='utf-8'))]
    log = (H / 'B93-20' / ('p20' if kind == 'plain' else 'p20L') / 'build.log').read_bytes().decode('utf-16')
    got = re.findall(r'^\s+(?:ok|skip|FAIL)\s+(\S+)', log, re.M)
    print(kind, 'mine', len(ids), 'b93-20 log', len(got), 'same order:', ids == got)
    if ids != got:
        for i, (a, b) in enumerate(zip(ids, got)):
            if a != b: print('first diff at', i, a, b); break
    sys.exit(0 if ids == got else 1)
out = os.environ.get('SRC3_OUT', r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22%s.html') % ('' if kind == 'plain' else '-lithium')
env = dict(os.environ, SRC3_STOCK=os.environ.get('SRC3_STOCK', str(H / 'B8-b93' / 'build' / 'stock-b93-ota.html')), REAPPLY_TAG_MODE='weave', REAPPLY_WEAVE_NEUTRAL=str(H / 'B33S-b93-33-stage' / 'tools' / 'weave-neutral.json'), B90_TAG=os.environ.get('SRC3_TAG', 'B93-22') + ('' if kind == 'plain' else 'L'),
           B93_EXTRA_PORTS=str(H / 'P1-pruned-injectors' / 'ports') + ';' + str(H / 'NET1-polyplus-connection' / 'ports') + ';' + ';'.join(str(H / 'B33S-b93-33-stage' / 'ports' / x) for x in ('INJ1', 'FB3', 'FB4')),  # B33S: + INJ1, FB3 ports (not ports-erd), FB4
           B93_FIRST_PORTS=str(H / 'RULE1-particles-polytone' / 'ports') + ';' + ';'.join(str(H / 'B33S-b93-33-stage' / 'ports' / x) for x in ('PX1', 'FB2')) + ';' + str(H / 'MIX2-polydium-oneconfig' / 'ports'))  # B33S: PX1 and FB2 first (each hand-over's rule)
cmd = [sys.executable, str(H / 'B33S-b93-33-stage' / 'tools' / 'build93_11s-b33s.py'), str(H / base), out] + extra
sys.exit(subprocess.run(cmd, env=env, cwd=str(H)).returncode)

