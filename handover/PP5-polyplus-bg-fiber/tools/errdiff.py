"""errdiff.py BASE.console.log NEW.console.log [max_s]: error/log-error kinds (digits and URLs' query cut) in NEW but not BASE, up to max_s seconds."""
import re, sys, collections
def kinds(p, mx):
    c = collections.Counter()
    for line in open(p, encoding='utf-8', errors='replace'):
        m = re.match(r'\s*([\d.]+) (error|log-error|pageerror|crash)\b(.*)', line)
        if not m or float(m.group(1)) > mx: continue
        k = re.sub(r'\?\S*', '?', m.group(3)); k = re.sub(r'\d+', 'N', k)[:200]
        c[m.group(2) + k] += 1
    return c
mx = float(sys.argv[3]) if len(sys.argv) > 3 else 1e9
a, b = kinds(sys.argv[1], mx), kinds(sys.argv[2], mx)
print('base kinds %d (%d lines), new kinds %d (%d lines)' % (len(a), sum(a.values()), len(b), sum(b.values())))
for k, n in b.most_common():
    if k not in a: print('NEW x%d  %s' % (n, k))
for k, n in a.most_common():
    if k not in b: print('GONE x%d  %s' % (n, k))
