import sys, glob, os
sys.path.insert(0, os.path.dirname(__file__))
import terrain
A = terrain.load(sys.argv[1])
ch = A[(-33, -26)]
for y, arr in sorted(ch['blocks'].items()):
    q = arr.count('?')
    if q: print('secY', y, 'unknown', q)
r = glob.glob(os.path.join(sys.argv[1], '**', 'region', 'r.-2.-1.mca'), recursive=True)[0]
for c in terrain.chunks_in_region(r):
    if (c.get('xPos'), c.get('zPos')) != (-33, -26): continue
    for s in c['sections']:
        bs = s.get('block_states')
        if bs and s.get('Y') in (2, 3):
            d = bs.get('data'); print(s.get('Y'), len(bs.get('palette', [])), len(d) if d else d, bs.get('palette')[:3], sorted(set(terrain.unpack(bs.get('palette',[]), d)))[:10] if d else None)

