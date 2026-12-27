"""pull.py JARNAME ENTRY OUT  (ENTRY may be nested 'a.jar!/b.class')"""
import zipfile, io, sys, os
D = r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods'
z = zipfile.ZipFile(os.path.join(D, sys.argv[1]))
parts = sys.argv[2].split('!/')
for p in parts[:-1]:
    z = zipfile.ZipFile(io.BytesIO(z.read(p)))
open(sys.argv[3], 'wb').write(z.read(parts[-1]))
