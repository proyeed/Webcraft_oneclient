import zipfile, io, json, os
M = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
def walk(z, path):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))), path + '!' + os.path.basename(n))
        elif n == 'fabric.mod.json':
            j = json.loads(z.read(n).decode('utf-8', 'replace'), strict=False)
            mx = j.get('mixins', [])
            print(path, j.get('id'), j.get('version'), mx)
for j in ['polyplus-2.4.1+26.2.jar', 'collective-26.2.0-8.67.jar', 'architectury-fabric-21.2.14.jar', 'betterscreens-4.0.4+26.2-fabric.jar']:
    walk(zipfile.ZipFile(os.path.join(M, j)), j)
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\engine\fabric-api.jar')
for n in z.namelist():
    if 'interaction' in n or 'protocol' in n:
        walk(zipfile.ZipFile(io.BytesIO(z.read(n))), n)
