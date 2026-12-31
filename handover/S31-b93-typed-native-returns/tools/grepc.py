"""S30: print context around each match of a literal in a file. usage: grepc.py file literal [before] [after] [max]"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
s = sys.argv[2]; b = int(sys.argv[3]) if len(sys.argv) > 3 else 200; a = int(sys.argv[4]) if len(sys.argv) > 4 else 400
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
i = 0; n = 0
while n < mx:
    i = t.find(s, i)
    if i < 0: break
    print('@%d: %s' % (i, t[max(0, i - b):i + a])); print('----'); i += 1; n += 1
print('count', t.count(s))
