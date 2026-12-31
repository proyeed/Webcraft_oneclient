# SPL1 copy of S35\tools\inputs.py adapted to B33S b93-33s: recipe dirs + B33S r620..r721 (B33S build.ps1 SRC3_EXTRA_DIRS), ports in B33S build22-b33s.py / build93_11s-b33s.py order.
"""S35: rebuild the exact reapply.py inputs of the B32 build (recipe list in order, port list in order, gpu, stock),
without building. Mirrors B32 build.ps1 -> build22.py -> build93_11s.py -> reapply.py argument order.
import: from inputs import load(kind) -> dict(recipes=[(dir, file, recipe)], ports=[dirs], gpu=path, stock=path)"""
import os, json, glob
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
B30, B31, B32 = H / 'B30-b93-30-build', H / 'B31-b93-31-build', H / 'B32-b93-32-build'
STOCK = H / 'SRC3-b93-source-190' / 'build' / 'stock-b93-190-hybrid.html'
EXTRA = [H / 'SRC3-b93-source-190' / 'recipes', H / 'B25-b93-25-build' / 'recipes', H / 'FPS1-b93-23-lobby-fps' / 'recipes',
         B30 / 'r500', B30 / 'r510', B30 / 'r520', B30 / 'r530', B30 / 'r540', B30 / 'r550', B30 / 'r560',
         B31 / 'r570', B31 / 'r590', B31 / 'r580', B32 / 'r600b'] + [H / 'B33S-b93-33-stage' / r for r in ('r620', 'r625', 'r633', 'r645', 'r646', 'r650', 'r700', 'r710', 'r720', 'r721')]
COMMON_A = ['S7-b93-startup']
PLAIN_B = ['S8-b93-one-reload', 'L2-early-ctor-plain']
LITH_B = ['L1-lithium-blockinfo', 'S8-b93-one-reload']
REST = ['L3-b93-6', 'S9-b93-join-reload', 'B93-7', 'S10-countdown', 'B93-9-alttab', 'B93-10-lobby-render',
        'P1-pruned-injectors', 'B93-12-lobby-avatar', 'NET1-polyplus-connection', 'B93-13', 'S11-startup-freezes',
        'S13-long-calls', 'S14-compile-cache', 'B93-15', 'B93-16-squish', 'B93-19-gpudiag', 'B93-20',
        'OPT1-empty-options', 'MSA1-microsoft-login', 'MIX2-polydium-oneconfig']
NEW = ['PP2-polyplus-login', 'CR1-lobby-crash', 'OPT2-options-still-empty', 'RLD1-false-webgpu-reload', 'FRZ1-msdf-glyph-sdf']


def load(kind, extra_after=()):
    base = H / ('B93-3/recipes' if kind == 'plain' else 'B93-3/recipesL')
    dirs = COMMON_A + (PLAIN_B if kind == 'plain' else LITH_B) + REST + NEW
    rdirs = [base] + [H / d / 'recipes' for d in dirs] + EXTRA + [Path(p) for p in extra_after]
    files = []
    for d in rdirs:
        assert d.is_dir(), d
        files += sorted(d.glob('*.json'))
    recipes = []
    for f in files:
        for r in json.load(open(f, encoding='utf-8')): recipes.append((str(f.parent), f.name, r))
    B90 = H / 'B90-beta90'; B6 = H / 'B93-3'
    Q = H / 'B33S-b93-33-stage' / 'ports'
    ports = [str(Q / 'PX1'), str(Q / 'FB2'), str(H / 'MIX2-polydium-oneconfig' / 'ports')]
    ports += [str(d) for d in sorted(p for p in (B6 / 'ports').iterdir() if p.is_dir() and any(p.glob('*.json')))]
    ports += [str(d) for d in sorted(p for p in (B90 / 'p1' / 'ports').iterdir() if p.is_dir())]
    ports += [str(H / 'P1-pruned-injectors' / 'ports'), str(H / 'NET1-polyplus-connection' / 'ports'), str(Q / 'INJ1'), str(Q / 'FB3'), str(Q / 'FB4')]
    ports += [str(H / 'P90-4-b90-start' / 'ports' / 'P90-4')]
    return dict(recipes=recipes, ports=ports, gpu=str(B90 / 'gpu-relocations.json'), stock=str(STOCK), files=[str(f) for f in files])
