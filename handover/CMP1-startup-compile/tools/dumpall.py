"""CMP1: dump every member (jvm, js_all, inline) of a page. usage: dumpall.py <html> <outdir>"""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
h = Html(sys.argv[1]); o = sys.argv[2]; os.makedirs(o, exist_ok=True)
for k, b in h.jvm_members().items(): open(os.path.join(o, 'jvm_' + k.replace('/', '_') + '.js'), 'wb').write(b); print('jvm', k, len(b))
for k, b in h.js_all_members().items(): open(os.path.join(o, 'all_' + k.replace('/', '_')), 'wb').write(b); print('all', k, len(b))
for i in range(len(h.inline)): open(os.path.join(o, 'inline_%d.js' % i), 'wb').write(h.inline_body(i)); print('inline', i)
for c in sorted(h.spans):
    try:
        b = h.body(c); open(os.path.join(o, 'chunk_' + c), 'wb').write(b if isinstance(b,bytes) else str(b).encode()); print('chunk', c, len(b))
    except Exception as e: print('chunk', c, 'ERR', e)
