import zipfile,io
def walk(z,prefix=''):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))),prefix+n+'!')
            except Exception: pass
        elif n.endswith('.class') and 'ScreenPlatform' in n: print(prefix+n)
walk(zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\OneConfig-26.2-fabric-1.9.5.jar'))
