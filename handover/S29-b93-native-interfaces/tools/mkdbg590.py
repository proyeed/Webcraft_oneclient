"""S28 debug copy of translator-590: records every method the 590 walk refuses (class, method, bound flag, insn) in
globalThis.__s28why and exposes __s28S / Wt. Diagnosis only; never shipped."""
import os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
t = open(os.path.join(S, 'scratch', 'translator-590.js'), encoding='utf-8').read()
a = 'stk.delete(m);K||st.memo'
assert t.count(a) == 1
rec = ('stk.delete(m);ok||globalThis.__s28why&&globalThis.__s28why.push([c&&c.name,m.name,m.descriptor,bd,i,'
       'I&&I[i]&&I[i].op,I&&I[i]&&I[i].pc,I&&I[i]&&P[I[i].idx]&&(P[I[i].idx].owner+"."+P[I[i].idx].name+(P[I[i].idx].descriptor||""))]);')
t = t.replace(a, rec + a[len('stk.delete(m);'):], 1)
a = 'function __s28Ok(l,T,y){'
assert t.count(a) == 1
t = t.replace(a, 'globalThis.__s28Sx=__s28S;globalThis.__s28Wt=Wt;' + a, 1)
open(os.path.join(S, 'scratch', 'tr-590-dbg.js'), 'w', encoding='utf-8').write(t)
print('dbg written')
