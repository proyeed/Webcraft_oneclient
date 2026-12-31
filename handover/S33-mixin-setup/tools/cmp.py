"""S33: compare harness outputs line by line against the first file. usage: cmp.py REF OTHER..."""
import sys, hashlib
ref = open(sys.argv[1], encoding='utf-8').read()
R = ref.split('\n')
print('%-22s lines %6d  ERR %4d  sha256 %s' % (sys.argv[1].split('\\')[-1], len(R), sum(l.startswith('ERR') for l in R), hashlib.sha256(ref.encode()).hexdigest()[:16]))
for p in sys.argv[2:]:
    t = open(p, encoding='utf-8').read(); L = t.split('\n')
    d = [i for i in range(max(len(R), len(L))) if (R[i] if i < len(R) else None) != (L[i] if i < len(L) else None)]
    print('%-22s lines %6d  ERR %4d  sha256 %s  differ from ref: %d lines%s' % (p.split('\\')[-1], len(L), sum(l.startswith('ERR') for l in L),
          hashlib.sha256(t.encode()).hexdigest()[:16], len(d), '  first: ' + repr(L[d[0]][:120]) if d else ''))
