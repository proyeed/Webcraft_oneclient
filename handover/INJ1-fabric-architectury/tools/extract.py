import zipfile, io, sys, os
D = sys.argv[1]
mc = zipfile.ZipFile(r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.3\minecraft-26.3-client.jar')
for n in mc.namelist():
    if n.startswith('net/minecraft/client/gui/screens/multiplayer/ServerSelectionList') or n.startswith('net/minecraft/server/level/ServerPlayerGameMode'):
        open(os.path.join(D, 'mc263-' + n.replace('/', '.')), 'wb').write(mc.read(n))
def walk(zf, path):
    for n in zf.namelist():
        if n.endswith('.jar'):
            walk(zipfile.ZipFile(io.BytesIO(zf.read(n))), path + '!' + n)
        elif ('ServerSelectionListOnlineServerEntryMixin' in n or 'MixinServerPlayerGameMode' in n or n.endswith('fabric-mod-protocol-api-v1.client.mixins.json') or n == 'architectury.mixins.json' or (n=='fabric.mod.json' and 'protocol' in path)):
            print(path, n)
            open(os.path.join(D, path.split('!')[-1].split('/')[-1] + '--' + n.replace('/', '.')), 'wb').write(zf.read(n))
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
for j in ['architectury-fabric-21.2.14.jar', 'fabric-api-0.161.0+26.2.jar']:
    walk(zipfile.ZipFile(os.path.join(M, j)), j)
