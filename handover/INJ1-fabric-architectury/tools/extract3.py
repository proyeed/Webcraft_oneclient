import zipfile,sys
for j in [r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\client-26.3-patched.jar', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\game263\build\libs\game263-reconstructed-flipped.jar', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\target_teavm_263\build\mod-engine\engine.jar']:
    z=zipfile.ZipFile(j)
    for n in z.namelist():
        if 'ServerSelectionList$OnlineServerEntry' in n or n.endswith('server/level/ServerPlayerGameMode.class'):
            tag=j.split('\\')[-1].split('.')[0]
            out='port-'+tag+'-'+n.replace('/','.')
            open(out,'wb').write(z.read(n)); print(j.split('\\')[-1], n, z.getinfo(n).file_size)
