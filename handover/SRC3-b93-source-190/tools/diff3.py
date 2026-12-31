import sys, os, difflib, importlib.util
sp = importlib.util.spec_from_file_location('se', r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py')
src = open(sp.origin).read().split("JS = (")[0]
g = {}; exec(src, g); Html = g['Html']
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'; o = H + r'\SRC3-b93-source-190\diff'; os.makedirs(o, exist_ok=True)
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
print('p-ppmd head', s.raw('p-ppmd')[:24], b.raw('p-ppmd')[:24])
sb, bb = s.boot_slots(), b.boot_slots()
print('boot slots', [len(x) for x in sb], [len(x) for x in bb], [x == y for x, y in zip(sb, bb)])
J1, J2 = s.jvm_members(), b.jvm_members()
for k in J1: print('jvm', k, len(J1[k]), len(J2.get(k, b'')), J1[k] == J2.get(k))
def dump(tag, A, B):
    open(o + '\\' + tag + '.stock', 'wb').write(A); open(o + '\\' + tag + '.src', 'wb').write(B)
    a, c = A.decode('utf-8', 'replace'), B.decode('utf-8', 'replace')
    sm = difflib.SequenceMatcher(None, a, c, autojunk=False) if len(a) < 200000 else None
    if sm:
        for t, i1, i2, j1, j2 in [x for x in sm.get_opcodes() if x[0] != 'equal'][:8]: print('  ', tag, t, repr(a[max(0,i1-40):i2+40][:240]), '->', repr(c[max(0,j1-40):j2+40][:240]))
for i, (x, y) in enumerate(zip(sb, bb)):
    if x != y: dump('boot%d' % i, x, y)
for k in J1:
    if J1[k] != J2.get(k): dump('jvm_' + str(k), J1[k], J2[k])
try:
    A1, A2 = s.js_all_members(), b.js_all_members()
    for k in sorted(set(A1) | set(A2)):
        if A1.get(k) != A2.get(k): print('js_all', k, len(A1.get(k) or b''), len(A2.get(k) or b'')); dump('jsall_' + str(k).replace('/', '_'), A1.get(k) or b'', A2.get(k) or b'')
    print('js_all members', len(A1), len(A2))
except Exception as e: print('js_all err', repr(e))
