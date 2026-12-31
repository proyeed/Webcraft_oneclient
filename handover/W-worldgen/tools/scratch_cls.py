import os, sys
E = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\engine-classes'
needles = [n.encode() for n in sys.argv[1:]]
for r, d, f in os.walk(E):
    for x in f:
        if not x.endswith('.class'): continue
        b = open(os.path.join(r, x), 'rb').read()
        for n in needles:
            if n in b: print(n.decode(), os.path.join(r, x)[len(E):])
