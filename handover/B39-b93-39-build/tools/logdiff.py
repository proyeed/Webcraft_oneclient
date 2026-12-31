# B38: compare B37's and B38's build logs line by line after normalising build names, cache tags, sizes and keys.
import re, sys, difflib
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
def norm(p, n):
    s = open(p, encoding='utf-8', errors='replace').read()
    s = s.replace('B%s-b93-%s-build' % (n, n), 'BX').replace('b93-%s' % n, 'bX').replace('B93-%s' % n, 'BX')
    s = s.replace(r'BX\inputs\r740b', r'B34S-b93-34-stage\inputs\r740')
    s = re.sub(r'wc-[0-9a-f]{10}', 'wc-T', s)
    return s.splitlines()
for k in ('lithium', 'plain'):
    a = norm(H + r'\B37-b93-37-build\logs\build-%s.log' % k, '37'); b = norm(H + r'\B38-b93-38-build\logs\build-%s.log' % k, '38')
    d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and not l.startswith(('---', '+++'))]
    print('==', k, 'lines', len(a), len(b), 'differing lines', len(d))
    for l in d: print('  ' + l[:300])
