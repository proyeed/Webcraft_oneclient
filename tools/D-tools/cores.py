import json, sys
rs = json.load(open(sys.argv[1], encoding='utf-8'))
mx = int(sys.argv[2]) if len(sys.argv) > 2 else 600
for r in rs:
    if r['status'] not in ('OK', 'CONFLICT'): print('#', r['n'], r['status']); continue
    a, b = r['anchor'], r['replacement']
    p = 0
    while p < min(len(a), len(b)) and a[p] == b[p]: p += 1
    s = 0
    while s < min(len(a), len(b)) - p and a[-1 - s] == b[-1 - s]: s += 1
    print('#', r['n'], r['status'], 'renamed', r['renamed'], 'unmapped', r['unmapped'])
    print('   CTX ', a[max(0, p - 120):p])
    print('   OLD ', a[p:len(a) - s][:mx])
    print('   NEW ', b[p:len(b) - s][:mx])
    print('   POST', a[len(a) - s:len(a) - s + 80])
