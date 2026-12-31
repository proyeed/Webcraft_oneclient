import sys, hashlib, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
s = Html(H + r'\B8-b93\build\stock-b93-ota.html'); b = Html(H + r'\SRC3-b93-source-190\build\src-b93-190-offline-sound.html')
for m in ('webcraft-version', 'minecraft-cache-key'): print(m, '|', (s.meta(m) or '')[:120], '|', (b.meta(m) or '')[:120])
def cmp(name, A, B):
    print('==', name, 'stock', len(A), 'source', len(B))
    for k in sorted(set(A) | set(B)):
        a, c = A.get(k), B.get(k)
        if a != c: print('  %-50s stock %s source %s' % (k, None if a is None else len(a), None if c is None else len(c)))
sb, bb = s.boot_slots(), b.boot_slots()
cmp('p-boot slots', {i: v for i, v in enumerate(sb)}, {i: v for i, v in enumerate(bb)})
def md(ms): return {(k.decode() if isinstance(k, bytes) else k): v for k, v in (ms.items() if isinstance(ms, dict) else ms)}
J1, J2 = md(s.jvm_members()), md(b.jvm_members()); cmp('p-jvm members', J1, J2)
A1, A2 = md(s.js_all_members()), md(b.js_all_members()); cmp('js_all members', A1, A2)
out = H + r'\SRC3-b93-source-190\diff'; os.makedirs(out, exist_ok=True)
for tag, X, Y in (('boot', {str(i): v for i, v in enumerate(sb)}, {str(i): v for i, v in enumerate(bb)}), ('jvm', J1, J2), ('jsall', A1, A2)):
    for k in X:
        if k in Y and X[k] != Y[k]:
            n = tag + '_' + k.replace('/', '_').replace('\\', '_')
            open(os.path.join(out, n + '.stock'), 'wb').write(X[k]); open(os.path.join(out, n + '.src'), 'wb').write(Y[k])
