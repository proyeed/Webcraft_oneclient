"""strfind.py JARGLOB TEXT - class files (also nested) whose bytes contain TEXT."""
import zipfile, sys, glob, io
mods = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
needle = sys.argv[2].encode()
def walk(z, path):
    for n in z.namelist():
        if n.endswith('.jar'):
            try: walk(zipfile.ZipFile(io.BytesIO(z.read(n))), path + '!' + n)
            except Exception: pass
        elif n.endswith('.class') or n.endswith('.json'):
            if needle in z.read(n): print(path + '!' + n)
for f in sorted(glob.glob(mods + '\\' + sys.argv[1])):
    walk(zipfile.ZipFile(f), f.rsplit('\\', 1)[1])
