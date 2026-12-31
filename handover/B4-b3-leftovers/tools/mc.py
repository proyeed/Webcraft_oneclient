"""javap a class from the vanilla 26.2 or 26.3 client jar (Prism libraries).
Usage: python mc.py 26.2|26.3 a.b.C [method-regex]   (with a regex: bytecode of matching methods only)"""
import sys, os, re, zipfile, subprocess, tempfile
ver, cls = sys.argv[1], sys.argv[2].replace('.', '/')
jar = rf'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\{ver}\minecraft-{ver}-client.jar'
data = zipfile.ZipFile(jar).read(cls + '.class')
tmp = os.path.join(tempfile.gettempdir(), f'mc{ver}_' + cls.replace('/', '_').replace('$', '_') + '.class')
open(tmp, 'wb').write(data)
flt = sys.argv[3] if len(sys.argv) > 3 else None
out = subprocess.run(['javap', '-p', '-s'] + (['-c'] if flt else []) + [tmp], capture_output=True, text=True, errors='replace').stdout
if not flt:
    print(out)
else:
    on = False
    for l in out.splitlines():
        if l.startswith('  ') and not l.startswith('   ') and ('(' in l or l.strip().startswith('static {')):
            on = bool(re.search(flt, l))
        if on: print(l)
