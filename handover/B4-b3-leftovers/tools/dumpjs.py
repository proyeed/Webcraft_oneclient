"""Dump the scripts of a Webcraft beta.69+ HTML into a folder. Usage: python dumpjs.py <html> <outdir>"""
import sys, os
sys.path.insert(0, r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\D-beta70\tools')
from wc import Html
h = Html(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
if 'p-jvm' in h.spans:
    for k, v in h.jvm_members().items(): open(os.path.join(out, 'jvm_' + k + '.js'), 'wb').write(v)
for k, v in h.js_all_members().items(): open(os.path.join(out, 'js_all_' + k + '.js'), 'wb').write(v)
for i, v in enumerate(h.boot_slots()): open(os.path.join(out, 'boot_%d.js' % i), 'wb').write(v)
for i in range(len(h.inline)): open(os.path.join(out, 'inline_%d.js' % i), 'wb').write(h.inline_body(i))
print(sorted(os.listdir(out)))
