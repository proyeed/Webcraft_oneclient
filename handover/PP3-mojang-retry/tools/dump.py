import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k + '.js'), 'wb').write(b); print('jvm', k, len(b))
for i in range(len(h.inline)):
    b = h.inline_body(i)
    if b'webcraft-auth-vault-v1' in b: open(os.path.join(o, 'vault.js'), 'wb').write(b); print('vault', i, len(b))
