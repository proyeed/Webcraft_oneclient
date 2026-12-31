"""ctx.py FILE NEEDLE [BEFORE] [AFTER] [MAXHITS] - print context around literal hits in a big text file."""
import sys
p, n = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 600
a = int(sys.argv[4]) if len(sys.argv) > 4 else 400
mx = int(sys.argv[5]) if len(sys.argv) > 5 else 5
t = open(p, encoding='utf-8', errors='replace').read()
i = 0; k = 0
while k < mx:
    i = t.find(n, i)
    if i < 0: break
    print(f'@{i}:', t[max(0, i - b):i + a].replace('\n', '\\n')); print('-----')
    i += len(n); k += 1
print('hits shown', k)
