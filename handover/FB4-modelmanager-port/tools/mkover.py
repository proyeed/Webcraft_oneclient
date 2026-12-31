import zipfile,sys,os
D=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
n='net/fabricmc/fabric/mixin/client/model/loading/ModelManagerMixin.class'
for m in ['good','broken-desc','broken-reset','broken-ordinal']:
    with zipfile.ZipFile(os.path.join(D,'work','over-%s.zip'%m),'w') as z:
        z.writestr(n, open(os.path.join(D,'classes','fabric-ModelManagerMixin-%s.class'%m),'rb').read())
print('ok')
