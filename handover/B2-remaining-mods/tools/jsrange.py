"""Regex matches inside a char range of a JS file. Usage: python jsrange.py <file> <start> <end> <regex> [ctx=150] [max=20]"""
import sys, re
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
a, b = int(sys.argv[2]), int(sys.argv[3])
ctx = int(sys.argv[5]) if len(sys.argv) > 5 else 150
mx = int(sys.argv[6]) if len(sys.argv) > 6 else 20
seg = s[a:b]
ms = list(re.finditer(sys.argv[4], seg))
print('count', len(ms))
for m in ms[:mx]:
    print('@', a + m.start(), seg[max(0, m.start() - ctx):m.end() + ctx].replace('\n', ' '))
    print('--')
