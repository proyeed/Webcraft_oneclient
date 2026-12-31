"""Check which Minecraft members the classes of a mod package use that 26.3 (Webcraft engine-classes) lacks.
Usage: python jarrefs.py <jar glob> <package prefix, e.g. org/codeberg/zenxarch/matcomp/biome/>"""
import sys, zipfile, glob, io, os, tempfile, subprocess
H = os.path.dirname(os.path.abspath(__file__))
jar = glob.glob(os.path.join(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods', sys.argv[1]))[0]
pre = sys.argv[2]
tmp = tempfile.mkdtemp()
files = []
def walk(z):
    for n in z.namelist():
        if n.endswith('.jar'): walk(zipfile.ZipFile(io.BytesIO(z.read(n))))
        elif n.startswith(pre) and n.endswith('.class'):
            p = os.path.join(tmp, n.replace('/', '_')); open(p, 'wb').write(z.read(n)); files.append(p)
walk(zipfile.ZipFile(jar))
print(len(files), 'classes')
print(subprocess.run([sys.executable, os.path.join(H, 'checkrefs.py')] + files, capture_output=True, text=True).stdout)
