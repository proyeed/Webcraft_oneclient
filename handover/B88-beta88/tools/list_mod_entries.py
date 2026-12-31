"""List every mod (top-level and nested META-INF/jars) of the 140-jar set: id, file, entry names. Output JSON for unsupported_check.mjs."""
import zipfile, io, json, sys, os
src, out = sys.argv[1], sys.argv[2]
res = []
def walk(zf, file, parent, depth):
    names = zf.namelist()
    mid = None
    if 'fabric.mod.json' in names:
        try: mid = json.loads(zf.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False).get('id')
        except Exception as e: mid = None
    res.append({'file': file, 'id': mid, 'parent': parent, 'names': names})
    if depth > 4: return
    for n in names:
        if n.lower().startswith('meta-inf/jars/') and n.lower().endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(zf.read(n))), file + '!' + n, mid or parent, depth + 1)
            except Exception: pass
for f in sorted(os.listdir(src)):
    if f.endswith('.jar'): walk(zipfile.ZipFile(os.path.join(src, f)), f, None, 0)
json.dump(res, open(out, 'w'))
print(len(res), 'zips')
