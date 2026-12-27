"""Terrain-shape comparison (the part the noise, surface and aquifer passes decide) between two dumped saves.
Every block is classed as air / water / lava / ground; blocks that features place (logs, leaves, snow layers, plants,
ores, stone blobs) are skipped, because Webcraft's feature pass is order-dependent from run to run (two runs of the
SAME build differ there, see HANDOVER). Prints mismatching positions where both blocks are terrain-pass blocks.
W2: melon, cocoa and sulfur (26.3 sulfur_spike) added to the feature list; all three are feature blocks that also differ between two vanilla runs.
Usage: python terrain_shape.py <saveA> <saveB>"""
import sys, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain
FEATURE = ('log', 'leaves', 'snow', 'grass', 'fern', 'flower', 'dandelion', 'poppy', 'bush', 'vine', 'ore', 'granite', 'diorite',
           'andesite', 'tuff', 'gravel', 'clay', 'mushroom', 'sugar', 'kelp', 'seagrass', 'pumpkin', 'berry', 'lily', 'moss',
           'dripleaf', 'azalea', 'glow_lichen', 'dripstone', 'amethyst', 'calcite', 'basalt', 'obsidian', 'spawner', 'cobble', 'chest',
           'magma', 'ice', 'sand', 'sapling', 'bamboo', 'cactus', 'tulip', 'orchid', 'allium', 'bluet', 'daisy', 'cornflower', 'lilac',
           'peony', 'rose', 'melon', 'cocoa', 'sulfur', 'sunflower', 'pitcher', 'torch', 'rail', 'plank', 'fence', 'web', 'pointed', 'root', 'leaf', '?')
def cls(b):
    n = b.split('[')[0]
    if n in ('minecraft:air', 'minecraft:cave_air'): return 'air'
    if n == 'minecraft:water': return 'water'
    if n == 'minecraft:lava': return 'lava'
    if any(f in n for f in FEATURE): return None
    return 'ground'
A, B = terrain.load(sys.argv[1]), terrain.load(sys.argv[2])
diff = collections.Counter(); checked = 0; chunks = 0; first = []
for k in sorted(set(A) & set(B)):
    if A[k]['status'] != B[k]['status']: continue
    chunks += 1
    for y in set(A[k]['blocks']) | set(B[k]['blocks']):
        xa = A[k]['blocks'].get(y, ['minecraft:air'] * 4096); xb = B[k]['blocks'].get(y, ['minecraft:air'] * 4096)
        for i in range(4096):
            ca, cb = cls(xa[i]), cls(xb[i])
            if ca is None or cb is None: continue
            checked += 1
            if ca != cb:
                diff[(ca, cb)] += 1
                if len(first) < 8: first.append((k, y * 16 + (i >> 8), xa[i], xb[i]))
print('chunks', chunks, 'terrain-pass positions compared', checked, 'mismatches', sum(diff.values()), dict(diff))
for f in first: print('  ', f)

