"""Dump every script member of a Webcraft HTML: js_all/*, jvm/* (if p-jvm), boot/slotN, inline/N.
usage: extract.py <html> <outdir>"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wc import Html
h = Html(sys.argv[1]); out = sys.argv[2]
for sub in ('js_all', 'jvm', 'boot', 'inline'): os.makedirs(os.path.join(out, sub), exist_ok=True)
for k, v in h.js_all_members().items(): open(os.path.join(out, 'js_all', k + '.js'), 'wb').write(v)
if 'p-jvm' in h.spans:
    for k, v in h.jvm_members().items(): open(os.path.join(out, 'jvm', k + '.js'), 'wb').write(v)
for i, s in enumerate(h.boot_slots()): open(os.path.join(out, 'boot', 'slot%d.bin' % i), 'wb').write(s)
for i in range(len(h.inline)): open(os.path.join(out, 'inline', '%d.js' % i), 'wb').write(h.inline_body(i))
print('version', h.meta('webcraft-version'), 'key', h.meta('minecraft-cache-key'))
