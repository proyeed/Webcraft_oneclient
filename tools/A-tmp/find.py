"""find.py JARGLOB SUBSTRING - list class entries (also in nested jars) whose path contains SUBSTRING."""
import zipfile, sys, glob, io
mods = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
def walk(z, path):
    for n in z.namelist():
        if sys.argv[2] in n: print(path + '!' + n, z.getinfo(n).file_size)
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), path + '!' + n)
            except Exception: pass
for f in glob.glob(mods + '\\' + sys.argv[1]):
    walk(zipfile.ZipFile(f), f.rsplit('\\', 1)[1])
