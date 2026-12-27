r"""Map Webcraft engine-wasm offsets (the 'Throwable.java:<offset>' numbers in a Console stack) to engine methods.
The method number is the first i32.const in the function's prologue hook check (S5's finding); the engine table's
classes list gives the method in order: global method index = running count of methods over classes.
usage: where.py <engdir> <offset> [<offset> ...]   (engdir holds p-engine-wasm.bin and p-engine-table.bin)"""
import sys, os, json
sys.path.insert(0, r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-S1\tools')
from wasmdis import W
d = sys.argv[1]
w = W(os.path.join(d, 'p-engine-wasm.bin'))
t = json.load(open(os.path.join(d, 'p-engine-table.bin'), encoding='utf-8'))
S = t['strings']; meth = []
for c in t['classes']:
    cn = S[c[0]]; m = c[5]
    for i in range(0, len(m), 4): meth.append(cn + '.' + S[m[i]] + S[m[i + 1]])
for a in sys.argv[2:]:
    off = int(a); fi, k = w.func_of(off)
    ins = w.dis(fi)[:14]
    consts = [x[2] for x in ins if x[1] == 0x41]
    guess = []
    for c in consts[:3]:
        n = int(c)
        if 0 <= n < len(meth): guess.append('%d=%s' % (n, meth[n]))
    print(off, 'func', fi, 'consts', consts[:4], '|', ' ; '.join(guess)[:400])
    if '-v' in os.environ.get('WHERE', ''): print('   ', [(x[0], hex(x[1]), x[2]) for x in ins])
