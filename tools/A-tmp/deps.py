import zipfile, json, sys, glob, io
mods = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
def show(z, path, depth=0):
    try:
        j = json.loads(z.read('fabric.mod.json').decode('utf-8', 'replace'), strict=False)
    except Exception as e:
        print(' ' * depth, path, 'no fmj', e); return
    print(' ' * depth, path, j.get('id'), j.get('version'), 'depends=', j.get('depends'), 'breaks=', j.get('breaks'))
    for n in j.get('jars', []) if depth < 1 or '-r' in sys.argv else []:
        try:
            show(zipfile.ZipFile(io.BytesIO(z.read(n['file']))), n['file'], depth + 2)
        except Exception as e:
            print(' ' * depth, 'nested fail', n, e)
for pat in sys.argv[1:]:
    if pat.startswith('-'): continue
    for f in glob.glob(mods + '\\' + pat):
        show(zipfile.ZipFile(f), f.rsplit('\\', 1)[1])
