import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
p, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
A = Html(p)
def b(x): return x if isinstance(x, bytes) else x.encode('utf-8')
for i in range(len(A.inline)): open(os.path.join(out, 'inline%d.js' % i), 'wb').write(b(A.inline_body(i)))
for k, v in A.jvm_members().items(): open(os.path.join(out, 'jvm_' + k.replace('/', '_')), 'wb').write(b(v))
for k, v in A.js_all_members().items(): open(os.path.join(out, 'all_' + k.replace('/', '_')), 'wb').write(b(v))
for i, v in enumerate(A.boot_slots()): open(os.path.join(out, 'slot%d.js' % i), 'wb').write(b(v))
for c in sorted(A.spans):
    try: open(os.path.join(out, 'chunk_' + str(c).replace('/', '_')), 'wb').write(b(A.body(c)))
    except Exception as e: print('chunk', c, e)
print('ok')
