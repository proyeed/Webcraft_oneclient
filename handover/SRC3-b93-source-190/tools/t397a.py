src = open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\tools\splice_engine.py').read().split("JS = (")[0]
import sys; sys.argv = sys.argv[:1]
g = {}; exec(src, g); Html = g['Html']
h = Html(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\build\webcraft-v31-preview-b93-23-lithium.html')
b6 = h.boot_slots()[6].decode('utf-8')
i = b6.index('window.__rld1FixWasm=fix})();') + len('window.__rld1FixWasm=fix})();')
open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\SRC3-b93-source-190\eng\rld1-part.js', 'w', encoding='utf-8').write(b6[b6.index('"use strict";(function(){if(window.__rld1Wasm)'):i])
print('ok', i)
