import zipfile, io, glob, os
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
want = {'de/johni0702/minecraft/bobby/': 0, 'com/jvn/cirrus/': 0, 'net/irisshaders/iris/mixin/MixinGlCommandEncoder': 0}
hits = []
def walk(z, lab):
    for n in z.namelist():
        for k in want:
            if n.startswith(k): want[k] += 1; hits.append(lab + '!' + n)
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), lab + '!' + n)
            except Exception: pass
js = glob.glob(M + r'\*.jar')
for j in js: walk(zipfile.ZipFile(j), os.path.basename(j))
print('jars scanned', len(js)); print(want); print(sorted(set(h.split('!')[0] for h in hits)))
