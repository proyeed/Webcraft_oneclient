"""List classes in a vanilla client jar (26.2/26.3) or Webcraft's engine-classes whose bytes contain all given strings.
Usage: python jargrep.py 26.3|engine str1 [str2 ...]"""
import sys, os, zipfile
needles = [s.encode() for s in sys.argv[2:]]
if sys.argv[1] == 'engine':
    E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
    for d, _, fs in os.walk(E):
        for f in fs:
            b = open(os.path.join(d, f), 'rb').read()
            if all(n in b for n in needles): print(os.path.join(d, f)[len(E) + 1:])
else:
    v = sys.argv[1]
    z = zipfile.ZipFile(rf'C:\Users\JJ\AppData\Roaming\PrismLauncher\libraries\com\mojang\minecraft\{v}\minecraft-{v}-client.jar')
    for n in z.namelist():
        if n.endswith('.class'):
            b = z.read(n)
            if all(x in b for x in needles): print(n)
