"""find.py <file> <literal> [before] [after] [max]"""
import sys
f, k = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 300
a = int(sys.argv[4]) if len(sys.argv) > 4 else 300
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 3
s = open(f, encoding='utf-8', errors='replace').read()
i = 0; n = 0
while n < mx:
    i = s.find(k, i)
    if i < 0: break
    print('@', i, s[max(0, i - b):i + a].replace('\n', ' ')); print(); i += 1; n += 1
print('count', s.count(k))
