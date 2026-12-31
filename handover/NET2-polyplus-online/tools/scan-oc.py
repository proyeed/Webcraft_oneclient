import zipfile,io
j=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\OneConfig-26.2-fabric-1.9.5.jar'
z=zipfile.ZipFile(j)
def walk(z,prefix=''):
    for n in z.namelist():
        if n.endswith('.jar'):
            walk(zipfile.ZipFile(io.BytesIO(z.read(n))),prefix+n+'!/')
        elif n.endswith('.class'):
            d=z.read(n)
            for p in (b'Failed to getString',b'Failed to download file',b'data-v2.polyfrost',b'openConnection',b'HttpClient',b'Downloading sound'):
                if p in d: print(prefix+n, p.decode())
walk(z)
