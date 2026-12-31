import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-21-lithium.html')
o = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RLD1-false-webgpu-reload\src'
for i, b in enumerate(h.boot_slots()): open(os.path.join(o, 'boot%d.js' % i), 'wb').write(b)
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k + '.js'), 'wb').write(b); print('jvm', k, len(b))
for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k + '.js'), 'wb').write(b)
for i in range(len(h.inline)):
    try: open(os.path.join(o, 'inline%d.js' % i), 'wb').write(h.inline_body(i).encode('utf-8') if isinstance(h.inline_body(i), str) else h.inline_body(i))
    except Exception as e: print('inline', i, e)
