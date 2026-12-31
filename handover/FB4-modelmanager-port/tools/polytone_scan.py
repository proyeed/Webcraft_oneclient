import zipfile, subprocess, os, tempfile
z = zipfile.ZipFile(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\FB1-mojang-fallbacks\work\modcp-noplugin.zip')
tmp = tempfile.mkdtemp()
for n in z.namelist():
    if n.endswith('.class') and n.startswith('net/mehvahdjukaar/polytone') and (b'getSpecialModel' in z.read(n)):
        p = os.path.join(tmp, n.replace('/', '_')); open(p, 'wb').write(z.read(n))
        t = subprocess.run(['javap', '-c', '-p', p], capture_output=True, text=True).stdout
        cur=None; L=t.splitlines()
        for i,l in enumerate(L):
            if l.startswith('  ') and '(' in l and not l.startswith('   '): cur = l.strip()
            if 'getSpecialModel' in l and 'invoke' in l:
                print(n, '| in', cur[:160]); print('     ', ' / '.join(x.strip()[:90] for x in L[i:i+4]))
