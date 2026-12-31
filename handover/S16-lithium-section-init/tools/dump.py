import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-22-lithium.html')
o = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S16-lithium-section-init\src'
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k + '.js'), 'wb').write(b); print('jvm', k, len(b))
