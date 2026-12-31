"""In the vanilla 26.3 client jar, show bytecode around each 'new KeyEvent' (read-only). Usage: mcnew.py [class prefix]"""
import zipfile, subprocess, tempfile, os, sys
jar = r'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\26.3\minecraft-26.3-client.jar'
z = zipfile.ZipFile(jar)
pref = sys.argv[1] if len(sys.argv) > 1 else ''
for n in z.namelist():
    if not n.endswith('.class') or not n.startswith(pref): continue
    b = z.read(n)
    if b'net/minecraft/client/input/KeyEvent' not in b: continue
    p = os.path.join(tempfile.gettempdir(), 'mcnew.class'); open(p, 'wb').write(b)
    out = subprocess.run(['javap', '-c', '-p', p], capture_output=True, text=True, errors='replace').stdout.splitlines()
    meth = ''
    for i, l in enumerate(out):
        if l.startswith('  ') and not l.startswith('    ') and '(' in l: meth = l.strip()
        if 'Method net/minecraft/client/input/KeyEvent."<init>"' in l:
            print('==', n, '|', meth[:150])
            for x in out[max(0, i - 14):i + 1]: print('   ', x.strip()[:150])
