"""S17: dump b93-25-lithium's jvm members and js_all members to S17\src (read only on the build)."""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B25-b93-25-build\build\webcraft-v31-preview-b93-25-lithium.html')
o = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S17-b93-25-lobby-build-freeze\src'
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k.replace('/', '_') + '.js'), 'wb').write(b); print('jvm', k, len(b))
try:
    for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k.replace('/', '_')), 'wb').write(b); print('all', k, len(b))
except Exception as e: print('js_all failed', e)
for i in range(64):
    try: b = h.inline_body(i)
    except Exception: break
    if b: open(os.path.join(o, 'inline_%02d.js' % i), 'wb').write(b if isinstance(b, bytes) else b.encode()); print('inline', i, len(b))
