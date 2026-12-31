import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
i = 0
while True:
    try: b = h.inline_body(i)
    except Exception as e: break
    if b is None: break
    open(os.path.join(o, 'inline_%d.js' % i), 'wb').write(b if isinstance(b, bytes) else b.encode()); print('inline', i, len(b)); i += 1
for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k.replace('/', '_')), 'wb').write(b); print('all', k, len(b))
