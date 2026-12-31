# B40: compare B39's and B40's build logs line by line after normalising build names and cache tags.
import re, difflib
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
def norm(p, n):
    r = open(p, 'rb').read(); s = r.decode('utf-16') if r[:2] in (b'\xff\xfe', b'\xfe\xff') else r.decode('utf-8', 'replace')
    s = s.replace('B%s-b93-%s-build' % (n, n), 'BX').replace('b93-%s' % n, 'bX').replace('B93-%s' % n, 'BX')
    s = re.sub(r'wc-[0-9a-f]{10}', 'wc-T', s)
    return s.splitlines()
for k in ('lithium', 'plain'):
    a = norm(H + r'\B39-b93-39-build\logs\build-%s.log' % k, '39'); b = norm(H + r'\B40-b93-40-build\logs\build-%s.log' % k, '40')
    d = [l for l in difflib.unified_diff(a, b, lineterm='', n=0) if l[:1] in '+-' and not l.startswith(('---', '+++'))]
    print('==', k, 'lines', len(a), len(b), 'differing lines', len(d))
    for l in d: print('  ' + l[:300])
