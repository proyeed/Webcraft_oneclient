"""grep helper: g.py <file> <regex> [mintime] [max] [width]"""
import sys, re
f, pat = sys.argv[1], re.compile(sys.argv[2])
mint = float(sys.argv[3]) if len(sys.argv) > 3 else -1
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 40
w = int(sys.argv[5]) if len(sys.argv) > 5 else 260
n = 0
for line in open(f, encoding='utf-8', errors='replace'):
    if not pat.search(line): continue
    try: t = float(line.split()[0])
    except Exception: t = 1e9
    if t < mint: continue
    print(line.rstrip()[:w]); n += 1
    if n >= mx: break
