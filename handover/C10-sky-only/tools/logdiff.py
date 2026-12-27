"""C10: lines matching a pattern that are in one Console log and not the other. usage: logdiff.py A.log B.log pattern"""
import re, sys
pat = re.compile(sys.argv[3])


def lines(p):
    out = set()
    for ln in open(p, encoding='utf-8', errors='replace'):
        if pat.search(ln):
            out.add(re.sub(r'\d+(\.\d+)? ?ms', '', ln.strip())[:220])
    return out


a, b = lines(sys.argv[1]), lines(sys.argv[2])
print('only A:'); [print('  ', x) for x in sorted(a - b)]
print('only B:'); [print('  ', x) for x in sorted(b - a)]
