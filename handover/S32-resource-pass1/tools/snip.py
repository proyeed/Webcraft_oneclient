"""S32: print text of FILE at (line, col) pairs (0-based, as in cpuprofile callFrames). usage: snip.py FILE LEN line:col ..."""
import sys
L = open(sys.argv[1], encoding='utf8', errors='replace').read().split('\n'); n = int(sys.argv[2])
for lc in sys.argv[3:]:
    a, b = map(int, lc.split(':')); print('==== %s' % lc); print(L[a][max(0, b - 40):b + n]); print()
