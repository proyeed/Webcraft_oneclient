import re, sys, mmap
# usage: grep.py file pattern [ctx] [maxhits]
p = sys.argv[1]; pat = sys.argv[2].encode(); ctx = int(sys.argv[3]) if len(sys.argv) > 3 else 200
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20
f = open(p, 'rb'); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
lim = int(sys.argv[5]) if len(sys.argv) > 5 else len(mm)
n = 0
for m in re.finditer(re.escape(pat), mm[:lim]):
    print('@', m.start(), ':', mm[max(0, m.start() - ctx):m.end() + ctx].decode('utf-8', 'replace'))
    print('----')
    n += 1
    if n >= mx: break
print('hits shown', n)
