import zipfile,io
z=zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\OneConfig-26.2-fabric-1.9.5.jar')
u=zipfile.ZipFile(io.BytesIO(z.read('META-INF/jars/utils-1.9.5.jar')))
open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\P90-4-b90-start\scan\ScreenPlatform.class','wb').write(u.read('org/polyfrost/oneconfig/api/platform/v1/ScreenPlatform.class'))
def walk(zz,pre=''):
    for n in zz.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(zz.read(n))),pre+n+'!')
            except Exception: pass
        elif n.endswith('.class'):
            b=zz.read(n)
            if b'FramebufferRenderEvent' in b and 'mixin' in n.lower(): print(pre+n)
walk(z)


