"""grep.py FILE PATTERN [ctx=300] [max=20]  -- literal substring search with context"""
import sys
f, pat = sys.argv[1], sys.argv[2]
ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 300
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20
s = open(f, 'r', encoding='utf-8', errors='replace').read()
i, n = 0, 0
while True:
    i = s.find(pat, i)
    if i < 0: break
    n += 1
    if n <= mx:
        print('--- @%d' % i)
        print(s[max(0, i - ctx):i + len(pat) + ctx])
    i += len(pat)
print('== %d matches' % n)
