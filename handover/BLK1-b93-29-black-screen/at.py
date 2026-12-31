"""at.py FILE LITERAL [AFTER] [BEFORE] [NTH] : print text from BEFORE chars before to AFTER chars after the NTH (0-based) literal match."""
import sys
f, lit = sys.argv[1], sys.argv[2]
after = int(sys.argv[3]) if len(sys.argv) > 3 else 2000
before = int(sys.argv[4]) if len(sys.argv) > 4 else 0
nth = int(sys.argv[5]) if len(sys.argv) > 5 else 0
s = open(f, encoding='utf-8', errors='replace').read()
i = -1
for _ in range(nth + 1):
    i = s.find(lit, i + 1)
    if i < 0: sys.exit('not found')
print('@%d' % i)
print(s[max(0, i - before):i + after])
