import re, sys
t = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B8-b93\x93\jvm\js_translator.js', encoding='utf-8').read()
a = '"decode([B)[B"(e){return Z(vu(rh(M(e))))}}});'
print('anchor count', t.count(a), t.find(a))
lo, hi = 700000, 900000
for n in sys.argv[1:]:
    for p in ['function ' + n + '(', ',' + n + '=function', 'let ' + n + '=', ',' + n + '=(', ' ' + n + '=function', 'var ' + n + '=', ',' + n + '=e=>', ',' + n + '=']:
        for m in re.finditer(re.escape(p), t):
            if p == ',' + n + '=' and not (lo < m.start() < hi):
                continue
            print(n, repr(p), m.start(), t[m.start():m.start() + 200].replace('\n', ' '))
