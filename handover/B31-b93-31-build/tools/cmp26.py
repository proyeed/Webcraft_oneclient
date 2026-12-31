"""S26: compare two probe outputs line by line. usage: cmp.py a b"""
import sys
a = open(sys.argv[1], encoding='utf-8', newline='').read().split('\n'); b = open(sys.argv[2], encoding='utf-8', newline='').read().split('\n')
d = [i for i in range(max(len(a), len(b))) if (a[i] if i < len(a) else None) != (b[i] if i < len(b) else None)]
tok = sum(l.count(' ') for l in a)
print('lines', len(a), len(b), 'tokens~', tok, 'diff lines', len(d), 'bytes-equal', open(sys.argv[1], 'rb').read() == open(sys.argv[2], 'rb').read())
for i in d[:3]:
    print('  A', (a[i] if i < len(a) else None or '')[:240]); print('  B', (b[i] if i < len(b) else None or '')[:240])
