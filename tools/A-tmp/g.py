"""g.py FILE REGEX [MAXLEN] - grep a log (utf-8 or utf-16) with Python regex."""
import re, sys
p, rx = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 400
b = open(p, 'rb').read()
t = b.decode('utf-16', 'replace') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'replace')
r = re.compile(rx)
for l in t.splitlines():
    if r.search(l):
        print(l[:n])
