"""S33: print source around profile positions. usage: at.py FILE LINE:COL[:LEN] ...  (0-based line and col, as in .cpuprofile)"""
import sys
L = open(sys.argv[1], encoding='utf-8', errors='replace').read().split('\n')
for a in sys.argv[2:]:
    p = a.split(':'); ln, col = int(p[0]), int(p[1]); n = int(p[2]) if len(p) > 2 else 600
    print('=== %s' % a); print(L[ln][max(0, col - 40):col + n]); print()
