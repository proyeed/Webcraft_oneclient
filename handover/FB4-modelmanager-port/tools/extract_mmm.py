import zipfile,sys
z=zipfile.ZipFile(sys.argv[1])
n='net/fabricmc/fabric/mixin/client/model/loading/ModelManagerMixin.class'
open(sys.argv[2],'wb').write(z.read(n))
print(len(z.read(n)))
for x in z.namelist():
    if 'fabric-model-loading' in x and x.endswith('.json'): print(x)
