# BLK2 search helper. usage: g.py <file> <regex> [context=150] [max=10]
import sys, re
t = open(sys.argv[1], 'rb').read().decode('utf-8', 'replace')
c = int(sys.argv[3]) if len(sys.argv) > 3 else 150
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 10
ms = list(re.finditer(sys.argv[2], t))
print('matches', len(ms))
for m in ms[:mx]:
    print('@%d: %s' % (m.start(), t[max(0, m.start() - c):m.end() + c].replace('\n', '\\n')))
    print('----')
