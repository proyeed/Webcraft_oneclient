"""Print text around the first match of a literal (read from a file, so no shell quoting). Usage: python show.py <js> <literal-file> [before] [after]"""
import sys
s = open(sys.argv[1], encoding='utf-8').read()
lit = open(sys.argv[2], encoding='utf-8').read().rstrip('\n')
b = int(sys.argv[3]) if len(sys.argv) > 3 else 200
a = int(sys.argv[4]) if len(sys.argv) > 4 else 900
print('count', s.count(lit))
i = s.find(lit)
if i >= 0: print(s[max(0, i - b):i + a])
