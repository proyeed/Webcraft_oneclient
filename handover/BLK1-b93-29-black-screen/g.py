"""g.py FILE PATTERN [WIDTH] [MAX] : print WIDTH chars around each regex match (case-sensitive)."""
import sys, re
f, p = sys.argv[1], sys.argv[2]
w = int(sys.argv[3]) if len(sys.argv) > 3 else 300
mx = int(sys.argv[4]) if len(sys.argv) > 4 else 20
s = open(f, encoding='utf-8', errors='replace').read()
for i, m in enumerate(re.finditer(p, s)):
    if i >= mx: break
    a = max(0, m.start() - w); b = min(len(s), m.end() + w)
    print('@%d: %s\n----' % (m.start(), s[a:b].replace('\n', '\\n')))
