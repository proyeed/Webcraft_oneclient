"""Show context around a literal in a (minified) JS file.
Usage: python jsgrep.py <file> <literal> [before=1500] [after=600] [max=3]"""
import sys
f, lit = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
a = int(sys.argv[4]) if len(sys.argv) > 4 else 600
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 3
s = open(f, encoding='utf-8', errors='replace').read()
i, n = s.find(lit), 0
while i >= 0 and n < mx:
    print(f'==== at {i}')
    print(s[max(0, i - b):i + a])
    n += 1
    i = s.find(lit, i + 1)
print('count', s.count(lit))
