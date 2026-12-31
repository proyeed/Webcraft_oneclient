import zipfile,io,hashlib,os,sys
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n='net/fabricmc/fabric/mixin/client/model/loading/ModelManagerMixin.class'
z=zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar')
for j in z.namelist():
    if 'model-loading' in j and j.endswith('.jar'):
        b=zipfile.ZipFile(io.BytesIO(z.read(j))).read(n); print(j, len(b), hashlib.sha256(b).hexdigest())
o=open(os.path.join(D,'classes','fabric-ModelManagerMixin-original.class'),'rb').read(); print('FB4 original', len(o), hashlib.sha256(o).hexdigest())
# JJ's own fabric-api jar copy, for the record
M=r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
for f in os.listdir(M):
    if f.startswith('fabric-api'):
        zz=zipfile.ZipFile(os.path.join(M,f))
        for j in zz.namelist():
            if 'model-loading' in j and j.endswith('.jar'):
                b=zipfile.ZipFile(io.BytesIO(zz.read(j))).read(n); print(f, j, len(b), hashlib.sha256(b).hexdigest())
