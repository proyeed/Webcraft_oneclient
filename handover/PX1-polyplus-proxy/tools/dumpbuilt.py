import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
open(os.path.join(o, 'translator.js'), 'wb').write(h.jvm_members()['js_translator'])
open(os.path.join(o, 'vault.js'), 'wb').write(h.inline_body(0))
print('dumped', o)
