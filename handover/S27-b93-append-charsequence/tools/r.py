"""regex grep: r.py <file> <after> <regex>"""
import sys, re
t = open(sys.argv[1], encoding='utf-8').read()
a = int(sys.argv[2])
for m in list(re.finditer(sys.argv[3], t))[:int(sys.argv[4]) if len(sys.argv) > 4 else 8]:
    print('@', m.start(), t[m.start():m.start() + a].replace('\n', ' ')); print()
