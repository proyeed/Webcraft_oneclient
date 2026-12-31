import zipfile, subprocess, os, tempfile
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\work\modcp-noplugin.zip')
tmp = tempfile.mkdtemp()
for n in z.namelist():
    if n.endswith('resources/ModelManagerMixin.class') and 'obe' in n:
        p = os.path.join(tmp, 'x.class'); open(p, 'wb').write(z.read(n))
        print(n); print(subprocess.run(['javap', '-c', '-p', p], capture_output=True, text=True).stdout[:3000])
