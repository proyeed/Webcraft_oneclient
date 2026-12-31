"""WGP1: dump every text member of a Webcraft page (inline scripts, boot slots, jvm members, js_all members, chunk ids)
so the WebGPU / 'not for mods' code can be read offline. usage: dump.py PAGE.html OUTDIR"""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B90-beta90\tools')
from wc import Html
p, out = sys.argv[1:3]
os.makedirs(out, exist_ok=True)
A = Html(p)
def w(name, v):
    if isinstance(v, str): v = v.encode('utf-8')
    open(os.path.join(out, name), 'wb').write(v)
    print(name, len(v))
for i in range(len(A.inline)): w('inline%d.js' % i, A.inline_body(i))
for i, s in enumerate(A.boot_slots()): w('boot%d.js' % i, s)
for k, v in A.jvm_members().items(): w('jvm_' + k.replace('/', '_') + '.js', v)
for k, v in A.js_all_members().items(): w('jsall_' + k.replace('/', '_') + '.js', v)
print('chunks', sorted(A.spans))
for c in sorted(A.spans):
    try:
        b = A.body(c)
        w('chunk_' + str(c).replace('/', '_') + '.bin', b)
    except Exception as e:
        print('chunk', c, 'err', e)
