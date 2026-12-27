import zipfile,io,glob
for jar in glob.glob(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar'):
    def walk(z,pre):
        for n in z.namelist():
            if n.endswith('.jar'):
                try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))),pre+n+'!')
                except Exception: pass
            elif n.endswith('.class') and 'mixin' in n.lower():
                b=z.read(n)
                if b'\x00\x0brenderFrame' in b: print(jar.split('\\')[-1], pre+n)
    walk(zipfile.ZipFile(jar),'')
