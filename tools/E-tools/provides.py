import zipfile, json, glob, os, re
# Which of the 140 jars declare id or provides 'fabric-api' (and their minecraft dependency)?
for f in sorted(glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar')):
    try:
        z = zipfile.ZipFile(f); j = json.loads(re.sub(r'[\x00-\x1f]', ' ', z.read('fabric.mod.json').decode('utf-8', 'replace')), strict=False)
    except Exception as e: continue
    p = j.get('provides') or []
    if j.get('id') == 'fabric-api' or 'fabric-api' in p or 'fabric' in p:
        print(os.path.basename(f), j.get('id'), p, (j.get('depends') or {}).get('minecraft'))
