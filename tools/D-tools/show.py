import sys
# usage: show.py file needle [before] [after] [maxhits]
p, nd = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 300; a = int(sys.argv[4]) if len(sys.argv) > 4 else 300
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
t = open(p, encoding='utf-8').read(); i = -1; n = 0
nd = nd.encode().decode('unicode_escape') if '\\' in nd else nd
while n < mx:
    i = t.find(nd, i + 1)
    if i < 0: break
    print('@%d' % i); print(t[max(0, i - b):i + len(nd) + a]); print('-----'); n += 1
print('total', t.count(nd))
