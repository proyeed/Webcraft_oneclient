"""usage: python grep.py PATTERN [CTX] [FILEGLOB]  (literal search in src\\*, prints offsets and context)"""
import glob, os, sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\src'
p = sys.argv[1].encode('utf-8'); ctx = int(sys.argv[2]) if len(sys.argv) > 2 else 0
g = sys.argv[3] if len(sys.argv) > 3 else '*'
for f in sorted(glob.glob(os.path.join(S, g))):
    d = open(f, 'rb').read(); i = d.find(p); n = 0
    while i >= 0 and n < 8:
        print(os.path.basename(f), i)
        if ctx: print('   ', repr(d[max(0, i - ctx):i + len(p) + ctx].decode('utf-8', 'replace')))
        i = d.find(p, i + 1); n += 1
    if n == 8: print(os.path.basename(f), 'total', d.count(p))
