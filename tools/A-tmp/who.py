"""who.py ID - which jars (or nested jars) declare id or provides ID, and their minecraft dep."""
import zipfile, json, sys, glob, io
mods = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
want = sys.argv[1]
def scan(z, path, depth):
    try: j = json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False)
    except Exception: return
    if j.get('id') == want or want in (j.get('provides') or []):
        print(path, j.get('id'), j.get('version'), 'mc=', (j.get('depends') or {}).get('minecraft'))
    for n in j.get('jars', []):
        try: scan(zipfile.ZipFile(io.BytesIO(z.read(n['file']))), path + '!' + n['file'], depth + 1)
        except Exception: pass
for f in sorted(glob.glob(mods + '\\*.jar')):
    scan(zipfile.ZipFile(f), f.rsplit('\\', 1)[1], 0)
