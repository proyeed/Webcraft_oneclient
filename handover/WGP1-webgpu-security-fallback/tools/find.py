import re, sys
t = open(sys.argv[1], encoding='utf-8').read()
for m in re.finditer(r'(\w+)\.set\(W\[G\[(\w+)\]\[0\]\],\2\)', t):
    print('classNo?', m.start(), t[m.start() - 300:m.end() + 300]); print()
A = 'return 0!=(l.accessFlags&Yo)||"<clinit>"===l.name?null:en(i.name+"."+l.name)'
a = t.find(A); print('anchor', a, t.count(A))
c = t.rfind('compile:function(i,l){', 0, a); print('compile at', c, a - c)
# what are To and Yo
for v in ('Yo', 'To'):
    for m in re.finditer(r'[,;\s]' + v + r'=([^,;]{1,20})', t):
        print(v, m.start(), t[m.start():m.start() + 40])
