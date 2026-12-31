import sys, os, re
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(r'C:\Users\JJ\Desktop\Webcraft\webcraft-v31-preview-b93-20-lithium.html')
o = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\CR1-lobby-crash\src'
for i in range(len(h.inline)):
    b = h.inline_body(i); open(os.path.join(o, 'inline%d.js' % i), 'wb').write(b)
    print('inline', i, len(b), b[:200])
print([k for k in h.spans])
