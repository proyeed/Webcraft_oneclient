"""B27: compare a build log with B26's: counts of ok/FAIL/skip and the recipe lines that differ.  usage: cmplog.py NEW OLD"""
import sys, re
def lines(p):
    raw = open(p, 'rb').read(); t = (raw.decode('utf-16') if raw[:2] in (b'\xff\xfe', b'\xfe\xff') else raw.decode('utf-8', 'replace')).splitlines()
    return [l.rstrip() for l in t if re.match(r'\s*(ok|FAIL|skip|SKIP)\b', l)], t
for p in sys.argv[1:3]:
    r, t = lines(p)
    print(p); print('  ok %d  FAIL %d  skip %d' % (sum(l.lstrip().startswith('ok') for l in r), sum(l.lstrip().startswith('FAIL') for l in r),
                                                  sum(l.lstrip().lower().startswith('skip') for l in r)))
    for l in t:
        if 'syntax check' in l or 'fuzzy' in l.lower() and 'total' in l.lower() or 'ports' in l.lower() and 'load' in l.lower() or 'wrote' in l: print('  ' + l.strip()[:200])
a, _ = lines(sys.argv[1]); b, _ = lines(sys.argv[2]); sa, sb = set(a), set(b)
print('only in new:'); [print('  ' + l) for l in a if l not in sb]
print('only in old:'); [print('  ' + l) for l in b if l not in sa]

