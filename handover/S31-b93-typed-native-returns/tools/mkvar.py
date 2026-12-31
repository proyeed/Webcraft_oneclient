"""S30 (diagnosis only): variants of tools\\s30.js.txt written to tools\\s30-<name>.js.txt.
nr   = proofs and caches run exactly as in 600b, but every answer is false (nothing runs compiled through 600)
"""
import os, sys
T = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1]; src = sys.argv[2] if len(sys.argv) > 2 else 's30.js.txt'
t = open(os.path.join(T, src), encoding='utf-8').read()
oname = name if src == 's30.js.txt' else name + '-' + src.split('.')[0]
if name == 'nr':
    for a in ['return!!E[j].ok&&(l.__s29k=md,!0)', 'return!!ok&&(l.__s29k=md,!0)']:
        assert t.count(a) >= 1, a
        print(a, t.count(a))
        t = t.replace(a, 'return!1')
    assert '__s29k=md' not in t
if name == 'nr0':   # diagnosis: once a method has any cache entry, answer false at once (no guard checks); never compiled
    for a in ['return!!E[j].ok&&(l.__s29k=md,!0)', 'return!!ok&&(l.__s29k=md,!0)']:
        t = t.replace(a, 'return!1')
    a = 'else{if(h.dead&&1023&++h.n)return!1;'
    assert t.count(a) == 1
    t = t.replace(a, 'else{return!1;', 1)
if name == 'nr1':   # diagnosis: like nr0, and the proof walk itself is skipped (root signatures only, answer false)
    for a in ['return!!E[j].ok&&(l.__s29k=md,!0)', 'return!!ok&&(l.__s29k=md,!0)']:
        t = t.replace(a, 'return!1')
    a = 'else{if(h.dead&&1023&++h.n)return!1;'
    t = t.replace(a, 'else{return!1;', 1)
    a = 'ok=__s29W(l,c,md,0,st,ev);'
    assert t.count(a) == 1
    t = t.replace(a, 'ok=!1;', 1)
if name == 'off2':  # diagnosis: only the flag store, then false
    a = 'function __s29Ok(l,T,y,I,S){l.__s29k=null;'
    assert t.count(a) == 1
    t = t.replace(a, a + 'return!1;', 1)
if name == 'off3':  # diagnosis: the front runs, the proof function answers false at once (no cache is ever made)
    a = 'function __s29Ok1(l,T,y,I,S){'
    assert t.count(a) == 1
    t = t.replace(a, a + 'return!1;', 1)
if name == 'off':   # diagnosis: the Sa call sites stay, __s29Ok answers false before doing anything (no proofs at all)
    a = 'function __s29Ok(l,T,y,I,S){'
    assert t.count(a) == 1
    t = t.replace(a, a + 'return!1;', 1)
open(os.path.join(T, 's30-%s.js.txt' % oname), 'w', encoding='utf-8').write(t)
print('ok', oname)
