import sys
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
for tag, p in (('v3L', sys.argv[1]), ('v3P', sys.argv[2])):
    t = Html(p).jvm_members()['js_translator']; t = t.decode('utf-8') if isinstance(t, bytes) else t
    open(sys.argv[3] + '\\' + tag + '-page-translator.js', 'w', encoding='utf-8').write(t)
    print(tag, 'latchDef.engine=!0 x%d' % t.count('latchDef.engine=!0'))
