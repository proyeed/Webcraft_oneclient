"""Token diff of minified JS. usage: tokdiff.py a b [maxlen]"""
import sys, re, difflib
a = open(sys.argv[1], encoding='utf-8').read(); b = open(sys.argv[2], encoding='utf-8').read()
mx = int(sys.argv[3]) if len(sys.argv) > 3 else 1500
tok = lambda s: re.findall(r'[^;,{}()]*[;,{}()]?', s)
ta, tb = tok(a), tok(b)
sm = difflib.SequenceMatcher(None, ta, tb, autojunk=False)
pa = [0]
for t in ta: pa.append(pa[-1] + len(t))
n = 0
for tag, i1, i2, j1, j2 in sm.get_opcodes():
    if tag == 'equal': continue
    n += 1
    old = ''.join(ta[i1:i2]); new = ''.join(tb[j1:j2])
    ctx = a[max(0, pa[i1] - 150):pa[i1]]
    print('#%d %s at %d  oldlen=%d newlen=%d' % (n, tag, pa[i1], len(old), len(new)))
    print('  CTX: ' + ctx[-150:])
    print('  OLD: ' + old[:mx])
    print('  NEW: ' + new[:mx])
print('hunks', n)
