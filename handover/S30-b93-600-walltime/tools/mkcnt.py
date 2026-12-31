"""S30 (diagnosis only): counting copy of a 600-style translator. Wraps __s29Ok so each call is counted per method
(globalThis.__s30: Map md -> {n, t}); h600.js prints the table. usage: mkcnt.py in.js out.js"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
a = 'function __s29Ok(l,T,y,I,S){'
assert t.count(a) == 1
w = ('function __s29Ok(l,T,y,I,S){var md=T.__methodDef,M=globalThis.__s30||(globalThis.__s30=new Map),q=md&&M.get(md);'
     'md&&!q&&(M.set(md,q={n:0,t:0}),md.__s30n=(T.__clsObj&&T.__clsObj.name)+"."+md.name+md.descriptor);var r=__s29Ok0(l,T,y,I,S);q&&(q.n++,r&&q.t++);return r}'
     'function __s29Ok0(l,T,y,I,S){')
t = t.replace(a, w, 1)
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print('ok', sys.argv[2])
