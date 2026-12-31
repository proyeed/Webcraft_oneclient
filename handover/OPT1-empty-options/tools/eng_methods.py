import json, sys
t = json.load(open(sys.argv[1], encoding='utf-8')); S = t['strings']
want = set(sys.argv[2:])
for c in t['classes']:
    cn = S[c[0]]
    if cn in want:
        m = c[5]
        print(cn, 'flags', c[2], 'super', c[1] if c[1] < 0 else S[c[1]])
        for i in range(0, len(m), 4): print('   ', S[m[i]] + S[m[i+1]], m[i+2], m[i+3])
