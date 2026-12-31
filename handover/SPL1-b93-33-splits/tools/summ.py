# SPL1: summarise build logs. usage: python summ.py <log> [<log> ...]
# prints ok/FAIL/skip, exact x0/x2+ ids, fuzzy count, new-entry anchor kinds (620-721 ids), ports, tag, syntax.
import sys, re
for p in sys.argv[1:]:
    b = open(p, 'rb').read()
    t = b.decode('utf-16') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'replace')  # PS '>' writes UTF-16
    t = t.replace('\r\n', '\n')
    rows = re.findall(r'^\s+(ok|FAIL|skip)\s+(\S+)\s+(\S+)\s+(.*)$', t, re.M)
    n = {k: sum(1 for r in rows if r[0] == k) for k in ('ok', 'FAIL', 'skip')}
    multi = [r[1] for r in rows if re.search(r'\bx([2-9]|\d\d)\b', r[3])]
    zero = [r[1] for r in rows if r[0] != 'ok']
    fuzzy = sum(1 for r in rows if 'fuzzy' in r[3])
    new = [r for r in rows if re.match(r'(S32-620|FB4-625|S33-633|CMP1-64[56]|CMP2-650|NET2-700|HOOK2-710|PX1-72[01])', r[1])]
    newbad = [r[1] + ' ' + r[3] for r in new if r[3] != 'exact x1 renamed {}' or r[0] != 'ok']
    m = re.search(r'ports (\d+) gpu relocations (\d+) recipes (\d+) cache tag (\S+)', t)
    w = re.search(r'^weave tag: .*$', t, re.M); s = re.search(r'^syntax check: .*$', t, re.M)
    print('==', p)
    print('  ok %(ok)d FAIL %(FAIL)d skip %(skip)d' % n, '| not-ok:', zero)
    print('  multi-site (x2+):', len(multi), multi)
    print('  fuzzy lines:', fuzzy)
    print('  new b93-33s entries:', len(new), 'all exact x1 renamed {}:', not newbad, newbad)
    print('  new ids:', ' '.join(r[1] for r in new))
    print('  ports %s gpu %s recipes %s tag %s' % m.groups() if m else '  no stock line')
    print('  ', w.group(0) if w else 'weave tag: (jvm mode)', '|', s.group(0) if s else 'NO syntax line')
