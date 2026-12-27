r"""cfgregion.py HTML : print the mixin-config filter region of the built js_translator.js (around 'lithium.mixins.json')."""
import sys
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); t = h.jvm_members()['js_translator'].decode('utf-8', 'replace')
i = t.find('"lithium.mixins.json"')
a = t.rfind('((s,a,o)=>{try{', 0, i)
print(t[a:i + 1500])
