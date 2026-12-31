import sys, difflib, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
for cid in ('p-ppmd', 'p-wasm', 'p-rest', 'p-limg'): print(cid, s.enc(cid), b.enc(cid), s.raw(cid)[:16], b.raw(cid)[:16])
o = H + r'\SRC3-b93-source-190\diff'; os.makedirs(o, exist_ok=True)
sb, bb = s.boot_slots(), b.boot_slots()
for i in (0, 2):
    A = sb[i].decode('utf-8', 'replace'); B = bb[i].decode('utf-8', 'replace')
    open(o + '\\boot%d.stock.js' % i, 'w', encoding='utf-8').write(A); open(o + '\\boot%d.src.js' % i, 'w', encoding='utf-8').write(B)
    sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
    for op in [x for x in sm.get_opcodes() if x[0] != 'equal'][:6]:
        t, i1, i2, j1, j2 = op; print('boot', i, t, repr(A[i1:min(i2, i1+150)]), '->', repr(B[j1:min(j2, j1+150)]))
J1, J2 = s.jvm_members(), b.jvm_members()
k = [k for k in J1 if 'translator' in str(k)][0]
A = J1[k].decode('utf-8', 'replace'); B = J2[k].decode('utf-8', 'replace')
open(o + '\\translator.stock.js', 'w', encoding='utf-8').write(A); open(o + '\\translator.src.js', 'w', encoding='utf-8').write(B)
