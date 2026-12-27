"""Show Webcraft's shared queue method factory used for ConcurrentLinkedQueue (methods:t({})) in beta.70's
js_translator.js (read-only copy): the poll()/offer()/add() bodies near the CLQ registration."""
import re
X = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D\x-b70\jvm\js_translator.js'
s = open(X, encoding='utf-8').read()
at = s.index('ConcurrentLinkedQueue",{interfaces:[Gu+"Queue",lc,yc],methods:t({})')
seg = s[max(0, at - 30000):at]
for key in ('"poll()Ljava/lang/Object;"', '"offer(Ljava/lang/Object;)Z"', '"add(Ljava/lang/Object;)Z"', '"size()I"'):
    i = seg.rfind(key)
    print('== %s @%d\n%s\n' % (key, at - 30000 + i, seg[i:i + 700] if i >= 0 else 'not found'))
