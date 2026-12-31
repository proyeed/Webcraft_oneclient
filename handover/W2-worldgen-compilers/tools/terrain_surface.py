"""Surface-pass comparison between two dumped saves (what MaterialSystem.buildSurface's rules decide).
terrain_shape.py classes every solid block as 'ground', so a surface rule that picks dirt instead of grass, or sand
instead of sandstone, does not show there. This compares the block NAME (properties dropped: snowy/axis come from
later passes) at every position where both saves hold a block the overworld surface rules place. Positions where
either save holds anything else (air, fluids, feature blocks) are skipped. Features also place some of these blocks
(dirt under trees, sand/gravel/clay disks), so run a baseline pair of the same seed without surface mods first.
Usage: python terrain_surface.py <saveA> <saveB>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain
SURFACE = {'minecraft:' + n for n in (
    'stone', 'deepslate', 'grass_block', 'dirt', 'coarse_dirt', 'podzol', 'mycelium', 'rooted_dirt', 'mud', 'sand', 'red_sand',
    'sandstone', 'red_sandstone', 'gravel', 'terracotta', 'white_terracotta', 'orange_terracotta', 'yellow_terracotta',
    'brown_terracotta', 'red_terracotta', 'light_gray_terracotta', 'snow_block', 'powder_snow', 'packed_ice', 'ice', 'calcite',
    'bedrock', 'netherrack', 'end_stone', 'dirt_path')}
A, B = terrain.load(sys.argv[1]), terrain.load(sys.argv[2])
diff = collections.Counter(); checked = 0; chunks = 0; first = []
for k in sorted(set(A) & set(B)):
    if A[k]['status'] != B[k]['status']: continue
    chunks += 1
    for y in set(A[k]['blocks']) | set(B[k]['blocks']):
        xa = A[k]['blocks'].get(y, ['minecraft:air'] * 4096); xb = B[k]['blocks'].get(y, ['minecraft:air'] * 4096)
        for i in range(4096):
            na, nb = xa[i].split('[')[0], xb[i].split('[')[0]
            if na not in SURFACE or nb not in SURFACE: continue
            checked += 1
            if na != nb:
                diff[(na[10:], nb[10:])] += 1
                if len(first) < 10: first.append((k, y * 16 + (i >> 8), (i & 15, (i >> 4) & 15), na, nb))
print('chunks', chunks, 'surface positions compared', checked, 'mismatches', sum(diff.values()))
for pair, n in diff.most_common(15): print('  ', n, pair)
for f in first: print('  ', f)
