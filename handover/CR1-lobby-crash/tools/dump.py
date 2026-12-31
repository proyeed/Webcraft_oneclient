import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-20-lithium.html')
o = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CR1-lobby-crash\src'
for i, b in enumerate(h.boot_slots()): open(os.path.join(o, 'boot%d.js' % i), 'wb').write(b); print('boot', i, len(b))
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k + '.js'), 'wb').write(b); print('jvm', k, len(b))
for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k + '.js'), 'wb').write(b)
print('js_all', len(h.js_all_members()), 'inline', len(h.inline))
