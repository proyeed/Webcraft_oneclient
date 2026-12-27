"""check.py HTML: static checks of a built preview (no browser). Prints version meta, the updater-off edits, and markers."""
import sys, os, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('NODE', r'C:\Program Files\KiroCrew\KiroCrew.exe'); os.environ.setdefault('ELECTRON_RUN_AS_NODE', '1')
from wc import Html
p = sys.argv[1]
print('size', os.path.getsize(p))
print('sha256', hashlib.sha256(open(p, 'rb').read()).hexdigest())
h = Html(p)
print('webcraft-version', h.meta('webcraft-version'))
js = h.js_all_members()
up = js['js_updater']; up = up.decode('utf-8', 'replace') if isinstance(up, (bytes, bytearray)) else up
print('updater-no-inplace', 'function D(){return!1;try{' in up)
print('updater-no-check', 'function z(e){return m.checked=!0,m.available=!1,Promise.resolve(!1);' in up)
inl = ''.join(str(h.inline_body(i)) for i in range(len(h.inlines))) if hasattr(h, 'inlines') else ''
raw = open(p, 'rb').read()
print('ota-boot-override-off', b'!0||"file:"!==location.protocol' in raw or '!0||"file:"!==location.protocol' in inl)
jvm = h.jvm_members()
tr = jvm['js_translator']; tr = tr.decode('utf-8', 'replace') if isinstance(tr, (bytes, bytearray)) else tr
for m in ('[mods] A6:', 'S4-140', '_bgS3Served', 'requestIdleCallback', 'B88preview'):
    print('translator has', repr(m), m in tr)

