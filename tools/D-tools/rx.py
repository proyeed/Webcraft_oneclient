import sys, re
# usage: rx.py file regex [ctx] [max]
t = open(sys.argv[1], encoding='utf-8').read()
c = int(sys.argv[3]) if len(sys.argv) > 3 else 120; mx = int(sys.argv[4]) if len(sys.argv) > 4 else 10
n = 0
for m in re.finditer(sys.argv[2], t):
    print('@%d' % m.start(), t[max(0, m.start() - c):m.end() + c].replace('\n', ' ')); print('--'); n += 1
    if n >= mx: break
print('shown', n)
