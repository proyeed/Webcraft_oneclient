import sys, difflib
src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
A = s.js_all_members()['runtime'].decode(); B = b.js_all_members()['runtime'].decode()
S = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\site\wasm-gc\classes263.wasm-runtime.js', encoding='utf-8').read()
print('release runtime', len(A), 'src page runtime', len(B), 'site runtime', len(S), 'src page == site:', B == S)
open(H + r'\SRC3-b93-source-190\eng\runtime.release.js', 'w', encoding='utf-8').write(A); open(H + r'\SRC3-b93-source-190\eng\runtime.src.js', 'w', encoding='utf-8').write(B)
sm = difflib.SequenceMatcher(None, A, B, autojunk=False)
ops = [o for o in sm.get_opcodes() if o[0] != 'equal']; print('diff ops', len(ops), 'ratio', round(sm.ratio(), 4))
for t, i1, i2, j1, j2 in ops[:25]: print(t, repr(A[max(0,i1-30):i2+30][:160]), '->', repr(B[max(0,j1-30):j2+30][:160]))
