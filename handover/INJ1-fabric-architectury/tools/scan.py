import zipfile, io, os, glob
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
pats = [b'ServerSelectionList$OnlineServerEntry', b'net/minecraft/server/level/ServerPlayerGameMode']
def walk(z, path):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), path + '!' + os.path.basename(n))
            except Exception: pass
        elif n.endswith('.class') and 'mixin' in n.lower():
            b = z.read(n)
            if b'Lorg/spongepowered/asm/mixin/Mixin;' in b:
                for p in pats:
                    if p in b: print(p.decode().split('/')[-1], path, n)
for j in sorted(glob.glob(os.path.join(M, '*.jar'))) + [r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar']:
    walk(zipfile.ZipFile(j), os.path.basename(j))
