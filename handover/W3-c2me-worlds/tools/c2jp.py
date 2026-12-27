"""javap -c a class from the C2ME jar or its nested module jars. usage: c2jp.py <internal/Name> [method-substring]"""
import zipfile, io, sys, subprocess, tempfile, os
JAR = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\c2me-fabric-mc26.2-0.4.2-alpha.0.73.jar'
cls = sys.argv[1] + '.class'
def find(z):
    if cls in z.namelist(): return z.read(cls)
    for n in z.namelist():
        if n.endswith('.jar'):
            r = find(zipfile.ZipFile(io.BytesIO(z.read(n))))
            if r: return r
b = find(zipfile.ZipFile(JAR))
if not b: sys.exit('not found')
d = tempfile.mkdtemp(); p = os.path.join(d, os.path.basename(cls)); open(p, 'wb').write(b)
out = subprocess.run(['javap', '-c', '-p', p], capture_output=True, text=True).stdout
if len(sys.argv) > 2:
    keep, on = [], False
    for line in out.splitlines():
        if line.startswith('  ') and not line.startswith('   ') and '(' in line: on = sys.argv[2] in line
        if on: keep.append(line)
    out = '\n'.join(keep)
print(out)
