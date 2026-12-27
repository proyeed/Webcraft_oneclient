"""Which C2ME module classes mention a name (field / method / class). usage: c2refs.py name..."""
import sys, zipfile, glob
for j in sorted(glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\W-worldgen\ports\libs\nested\c2me-fabric-*.jar')):
    z = zipfile.ZipFile(j)
    for n in z.namelist():
        if not n.endswith('.class'): continue
        b = z.read(n)
        for key in sys.argv[1:]:
            if key.encode() in b: print(j.split('fabric-')[1].split('-mc26')[0], n, key)
