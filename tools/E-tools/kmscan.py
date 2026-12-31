import zipfile, glob, io, re, collections
pat = re.compile(rb'\(Ljava/lang/String;(?:Lcom/mojang/blaze3d/platform/InputConstants\$Type;)?I(?:Lnet/minecraft/client/KeyMapping\$Category;|Ljava/lang/String;)I?\)V')
res = collections.defaultdict(set)
def scan(z, name):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: scan(zipfile.ZipFile(io.BytesIO(z.read(n))), name)
            except Exception: pass
        elif n.endswith('.class'):
            b = z.read(n)
            if b'net/minecraft/client/KeyMapping' in b:
                for m in pat.findall(b): res[name].add(m.decode())
for j in glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar'):
    try: scan(zipfile.ZipFile(j), j.split('\\')[-1])
    except Exception as e: print('ERR', j, e)
for k, v in sorted(res.items()): print(k, sorted(v))
