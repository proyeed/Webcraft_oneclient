"""Count/locate regex matches in a big JS file. Usage: python jscount.py <file> <regex> [ctx=150] [max=10]"""
import sys, re
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 150
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 10
ms = list(re.finditer(sys.argv[2], s))
print('count', len(ms))
for m in ms[:mx]:
    print('@', m.start(), s[max(0, m.start() - ctx):m.end() + ctx].replace('\n', ' '))
    print('--')
