import zipfile,io,os
j=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\OneConfig-26.2-fabric-1.9.5.jar'
out=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\NET2-polyplus-online\oc'
z=zipfile.ZipFile(j)
for inner,pref in (('META-INF/jars/utils-1.9.5.jar','org/polyfrost/oneconfig/utils/v1/NetworkUtils'),('META-INF/jars/internal-1.9.5.jar','org/polyfrost/oneconfig/internal/ui/api/ThirdPartyModCategories')):
    iz=zipfile.ZipFile(io.BytesIO(z.read(inner)))
    for n in iz.namelist():
        if n.startswith(pref):
            p=os.path.join(out,n); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(iz.read(n))
for n in z.namelist():
    if n.startswith('org/polyfrost/oneconfig/internal/ui/sound/ExternalSounds'):
        p=os.path.join(out,n); os.makedirs(os.path.dirname(p),exist_ok=True); open(p,'wb').write(z.read(n))
