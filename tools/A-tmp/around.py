"""around.py LOG REGEX [BEFORE] [AFTER] [SKIPREGEX] - lines around the first match."""
import sys, re
b = open(sys.argv[1], 'rb').read()
t = b.decode('utf-16', 'replace') if b[:2] in (b'\xff\xfe', b'\xfe\xff') else b.decode('utf-8', 'replace')
L = t.splitlines()
bef = int(sys.argv[3]) if len(sys.argv) > 3 else 20
aft = int(sys.argv[4]) if len(sys.argv) > 4 else 5
skip = re.compile(sys.argv[5]) if len(sys.argv) > 5 else None
for i, l in enumerate(L):
    if re.search(sys.argv[2], l):
        for x in L[max(0, i - bef):i + aft + 1]:
            if skip and skip.search(x): continue
            print(x[:350])
        break
