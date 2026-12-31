import zipfile, io, sys, os
D = sys.argv[1]
def walk(zf, path):
    for n in zf.namelist():
        if n.endswith('.jar'):
            if 'protocol' in n: print('nested', n)
            walk(zipfile.ZipFile(io.BytesIO(zf.read(n))), path + '!' + n)
        elif 'protocol' in path and (n.endswith('.json') or 'ServerSelectionList' in n):
            print(path, n, zf.getinfo(n).file_size)
            open(os.path.join(D, 'wcfapi--' + n.replace('/', '.')), 'wb').write(zf.read(n))
walk(zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar'), 'fabric-api.jar')
