# B41 copy of B40 split-b40.py: B40\inputs\r811 (811 v2) -> B41\inputs\r811 (LATCH1 811 v3, byte copy, same name/id); output B41\build as b93-41, tag B93-41.
# B40 copy of B39 split-b39.py: + B40\inputs\r811 (LATCH1 811, byte copy) after B39\inputs\r810; output B40\build as b93-40, tag B93-40.
# B39 copy of B38 split-b38.py: + B39\inputs\r781 (CD2 781, byte copy) then B39\inputs\r810 (SCN1 810 only, byte copy) after r801; output B39\build as b93-39, tag B93-39.
# B38 copy of B37 split-b37.py: B34S inputs\r740 (NET4 740) -> B38\inputs\r740b (NET5 740b, byte copy); B37 inputs -> B38 byte copies; output B38\build as b93-38, tag B93-38.
# B37 copy of B36S split-b36.py: + B37\inputs\r800 (WGP1 recipe 800, byte copy) then B37\inputs\r801 (FRZ2 recipe 800 renamed 801, byte copy) after r790;
#   + B37\inputs\ports\FRZ2 (FRZ2 port, byte copy) as the FIRST ports dir; output B37\build as b93-37, tag B93-37.
# B36S copy of INT1 split-int1.py: adds B36S\inputs\r790 (BLK2 recipe 790, byte copy) after r780; output B36S\build as b93-36s, tag B93-36S.
# INT1 copy of B34S split.py: split 'b34' + INT1\inputs\r780 (CD1 recipe 780, byte copy) last; output INT1\build as b93-35s, tag B93-35S. Otherwise byte-equal.
# B34S copy of SPL1 split.py: adds split 'b34' (usage: python split.py b34 lithium|plain). Diff vs SPL1: this line, D, 'b34' entry, out name, B90_TAG.
# SPL1: one builder for the three b93-33s split check builds. usage: python split.py a|b|c lithium|plain
# Same chain as B33S (B33S\tools\build.ps1 -> build22-b33s.py -> build93_11s-b33s.py -> reapply.py), same stock, same
# B32 b93-32 recipe line, inputs byte-copied from B33S (SPL1\logs\inputs-sha256.txt). Only the set of b93-33s inputs differs:
#   a speed  : r620 r633 r645 r646 r650 + S35 (reapply.py copy, REAPPLY_TAG_MODE=weave + neutral list)
#   b mods   : r625 r710 + ports FB2 (FIRST), INJ1 FB3 FB4 (EXTRA); tag mode jvm (b93-32's)
#   c network: r700 r720 r721 + port PX1 (FIRST); tag mode jvm (b93-32's)
# Recipe dirs keep B33S's relative order (r620 r625 r633 r645 r646 r650 r700 r710 r720 r721).
import sys, os, subprocess
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
D = H / 'B34S-b93-34-stage'; I = D / 'inputs'
split, kind = sys.argv[1], sys.argv[2]
SPLITS = {
    'a': dict(rec=['r620', 'r633', 'r645', 'r646', 'r650'], first=[], extra=[], mode='weave'),
    'b': dict(rec=['r625', 'r710'], first=['FB2'], extra=['INJ1', 'FB3', 'FB4'], mode='jvm'),
    'c': dict(rec=['r700', 'r720', 'r721'], first=['PX1'], extra=[], mode='jvm'),
    # B34S: b93-34s = 'all' + r740 (NET4, after r721; replaces NET3 730, which was never on this line) + RULE1 ports at the very front.
    # inputs\r650 now holds CMP3 650 v2 (CMP2's 650 removed); tools\weavetag.py is CMP3 v2 (reapply.py imports it from its own dir).
    'b34': dict(rec=['r620', 'r625', 'r633', 'r645', 'r646', 'r650', 'r700', 'r710', 'r720', 'r721', 'r740'],
                first=['RULE1', 'PX1', 'FB2'], extra=['INJ1', 'FB3', 'FB4'], mode='weave'),
    # control: everything, must reproduce B33S's b93-33s pages byte for byte (proves this builder = B33S's chain)
    'all': dict(rec=['r620', 'r625', 'r633', 'r645', 'r646', 'r650', 'r700', 'r710', 'r720', 'r721'],
                first=['PX1', 'FB2'], extra=['INJ1', 'FB3', 'FB4'], mode='weave'),
}[split]
B30, B31, B32 = H / 'B30-b93-30-build', H / 'B31-b93-31-build', H / 'B32-b93-32-build'
b32_line = [H / 'SRC3-b93-source-190' / 'recipes', H / 'B25-b93-25-build' / 'recipes', H / 'FPS1-b93-23-lobby-fps' / 'recipes'] + \
    [B30 / r for r in ('r500', 'r510', 'r520', 'r530', 'r540', 'r550', 'r560')] + [B31 / 'r570', B31 / 'r590', B31 / 'r580', B32 / 'r600b']
# --- from build22.py (SRC3, via build22-b33s.py) ---
COMMON_A = ['S7-b93-startup']
PLAIN_B = ['S8-b93-one-reload', 'L2-early-ctor-plain']
LITH_B = ['L1-lithium-blockinfo', 'S8-b93-one-reload']
REST = ['L3-b93-6', 'S9-b93-join-reload', 'B93-7', 'S10-countdown', 'B93-9-alttab', 'B93-10-lobby-render',
        'P1-pruned-injectors', 'B93-12-lobby-avatar', 'NET1-polyplus-connection', 'B93-13', 'S11-startup-freezes',
        'S13-long-calls', 'S14-compile-cache', 'B93-15', 'B93-16-squish', 'B93-19-gpudiag', 'B93-20',
        'OPT1-empty-options', 'MSA1-microsoft-login', 'MIX2-polydium-oneconfig']
NEW = ['PP2-polyplus-login', 'CR1-lobby-crash', 'OPT2-options-still-empty', 'RLD1-false-webgpu-reload', 'FRZ1-msdf-glyph-sdf']
base = H / ('B93-3\\recipes' if kind == 'plain' else 'B93-3\\recipesL')
dirs = COMMON_A + (PLAIN_B if kind == 'plain' else LITH_B) + REST + NEW
extra = [H / d / 'recipes' for d in dirs] + b32_line + [(H / 'B38-b93-38-build' / 'inputs' / 'r740b' if r == 'r740' else I / r) for r in SPLITS['rec']] + [H / 'INT1-b93-35-stage' / 'inputs' / 'r780'] + [H / 'B36S-b93-36-stage' / 'inputs' / 'r790'] + [H / 'B38-b93-38-build' / 'inputs' / 'r800', H / 'B38-b93-38-build' / 'inputs' / 'r801', H / 'B39-b93-39-build' / 'inputs' / 'r781', H / 'B39-b93-39-build' / 'inputs' / 'r810', H / 'B41-b93-41-build' / 'inputs' / 'r811']
for d in extra:
    assert d.is_dir(), d
out = str(H / 'B41-b93-41-build' / 'build' / ('webcraft-v31-preview-b93-%s%s.html' % ({'b34': '41'}.get(split, '33' + split), '' if kind == 'plain' else '-lithium')))
first = [H / 'B38-b93-38-build' / 'inputs' / 'ports' / 'FRZ2'] + [I / 'ports' / x for x in SPLITS['first']] + [H / 'MIX2-polydium-oneconfig' / 'ports']
xports = [H / 'P1-pruned-injectors' / 'ports', H / 'NET1-polyplus-connection' / 'ports'] + [I / 'ports' / x for x in SPLITS['extra']]
env = dict(os.environ, SRC3_STOCK=str(H / 'SRC3-b93-source-190' / 'build' / 'stock-b93-190-hybrid.html'),
           REAPPLY_TAG_MODE=SPLITS['mode'], B90_TAG=('B93-41' if split == 'b34' else 'B93-33' + ('S' if split == 'all' else split.upper())) + ('' if kind == 'plain' else 'L'),
           NODE=r'C:\Program Files\KiroCrew\KiroCrew.exe', ELECTRON_RUN_AS_NODE='1')
if SPLITS['mode'] == 'weave':
    env['REAPPLY_WEAVE_NEUTRAL'] = str(D / 'tools' / 'weave-neutral.json')
# --- from build93_11s.py (SRC3, via build93_11s-b33s.py) ---
B90 = H / 'B90-beta90'; B6 = H / 'B93-3'
# S35's reapply.py = B90 reapply.py + weave mode; in jvm mode its path is B90's (S35 HANDOVER). Splits b/c use B90's own file.
reapply = D / 'tools' / 'reapply.py' if SPLITS['mode'] == 'weave' else B90 / 'tools' / 'reapply.py'
cmd = [sys.executable, str(reapply), env['SRC3_STOCK'], out]
for x in sorted(base.glob('*.json')): cmd += ['--recipes', str(x)]
for e in extra:
    for x in sorted(e.glob('*.json')): cmd += ['--recipes', str(x)]
for d in first: cmd += ['--ports', str(d)]
for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json'))): cmd += ['--ports', str(d)]
for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir()): cmd += ['--ports', str(d)]
for d in xports: cmd += ['--ports', str(d)]
cmd += ['--ports', str(H / 'P90-4-b90-start' / 'ports' / 'P90-4'), '--gpu', str(B90 / 'gpu-relocations.json'), '--tag', env['B90_TAG']]
print('SPL1 split', split, kind, 'reapply', reapply, 'mode', SPLITS['mode'], len(cmd), 'args', flush=True)
sys.exit(subprocess.run(cmd, env=env, cwd=str(H)).returncode)
