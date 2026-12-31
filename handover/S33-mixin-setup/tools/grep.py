"""S33: grep a big one-line JS file. usage: grep.py FILE PATTERN [context=150] [max=20]"""
import sys, re
s = open(sys.argv[1], encoding='utf-8', errors='replace').read()
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 150; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20
ms = list(re.finditer(sys.argv[2], s)); print('matches', len(ms))
for m in ms[:mx]: print(m.start(), repr(s[max(0, m.start() - ctx):m.end() + ctx])); print()
