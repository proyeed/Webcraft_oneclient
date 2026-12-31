import zipfile, subprocess, os, tempfile
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\work\modcp-noplugin.zip')
tmp = tempfile.mkdtemp()
for n in z.namelist():
    if n.endswith('.class') and (n.startswith('org/polyfrost/overflowanimations') or n.startswith('net/mehvahdjukaar/polytone/platform')) and b'ExtraModelKey' in z.read(n):
        p = os.path.join(tmp, n.replace('/', '_')); open(p, 'wb').write(z.read(n))
        t = subprocess.run(['javap', '-c', '-p', p], capture_output=True, text=True).stdout
        print('=====', n)
        cur = None
        for l in t.splitlines():
            if l.startswith('  ') and '(' in l and not l.startswith('   '): cur = l.strip()
            if 'getModel' in l or 'ExtraModelKey' in l and 'invoke' in l: print('  in', cur, '\n     ', l.strip()[:200])
