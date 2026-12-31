"""ctx.py <file> <needle> [before] [after] [maxhits]: print text around each occurrence"""
import sys
f, n = sys.argv[1], sys.argv[2]
b = int(sys.argv[3]) if len(sys.argv) > 3 else 300
a = int(sys.argv[4]) if len(sys.argv) > 4 else 600
m = int(sys.argv[5]) if len(sys.argv) > 5 else 3
s = open(f, encoding='utf-8', errors='replace').read()
i = -1
for k in range(m):
    i = s.find(n, i + 1)
    if i < 0: break
    print('=== @%d' % i); print(s[max(0, i - b):i + a]); print()
