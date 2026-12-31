"""Print the world seed and spawn of a dumped save. Usage: python seedof.py <save files dir>"""
import sys, os, gzip, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import terrain
for name in ('world_gen_settings.dat', 'level.dat'):
    for p in glob.glob(os.path.join(sys.argv[1], '**', name), recursive=True):
        raw = open(p, 'rb').read()
        try: raw = gzip.decompress(raw)
        except Exception: pass
        d = terrain.nbt_read(raw)
        def walk(x, path=''):
            if isinstance(x, dict):
                for k, v in x.items(): walk(v, path + '/' + k)
            elif any(t in path.lower() for t in ('seed', 'spawn', 'pos')) and not isinstance(x, (bytes,)):
                print(name, path, x)
        walk(d)
