"""jarscan.py JAR PATTERN... : list entries (also in nested jars) whose bytes contain any pattern"""
import sys, zipfile, io, re
pats = [p.encode() for p in sys.argv[2:]]
def scan(z, pre):
    for n in z.namelist():
        b = z.read(n)
        if n.endswith('.jar'):
            scan(zipfile.ZipFile(io.BytesIO(b)), pre + n + '!/')
            continue
        hit = [p.decode() for p in pats if p in b]
        if hit: print(pre + n, len(b), hit)
scan(zipfile.ZipFile(sys.argv[1]), '')
