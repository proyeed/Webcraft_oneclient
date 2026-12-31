import sys, os, hashlib, base64, json, html, re
sys.path.insert(0, os.path.dirname(__file__))
from chunks import chunks, decode, x
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D'
c = chunks(W + r'\webcraft-26.3.3-beta.69.html')
head = open(W + r'\webcraft-26.3.3-beta.69.html','rb').read(200000)
meta = json.loads(html.unescape(re.search(rb'name="webcraft-ota-hashes" content="([^"]+)"', head).group(1).decode()))
print('meta keys', list(meta))
pb = c['p-boot'][1]
print('p-boot body sha', hashlib.sha256(pb).hexdigest()[:12], 'b64dec sha', hashlib.sha256(base64.b64decode(pb)).hexdigest()[:12], 'meta', meta['p-boot'][:12])
for k, (enc, body) in c.items():
    if enc == 'uutf4':
        raw = x.uutf4_html_decode(body.decode())
        re_enc = x.uutf4_html_encode(raw).encode()
        print(k, 'uutf4 roundtrip', re_enc == body)
    if enc == 'b64':
        raw = base64.b64decode(body)
        print(k, 'b64 roundtrip', base64.b64encode(raw) == body, body[:20], body[-20:])
print('p-engine', c['p-engine'][1])
print(open(W + r'\b70-chunks\p-engine.bin', 'rb').read())
# cache key formulas
def h(*parts):
    s = hashlib.sha256()
    for p in parts: s.update(p)
    return s.hexdigest()[:16]
raw = {k: decode(*c[k]) for k in ('p-rest', 'p-ppmd', 'p-limg', 'p-jvm', 'p-wasm', 'p-boot')}
print('b69 key', re.search(rb'minecraft-cache-key" content="([^"]+)"', head).group(1))
print('rest+ppmd+limg', h(raw['p-rest'], raw['p-ppmd'], raw['p-limg']))
print('rest+ppmd+limg+jvm', h(raw['p-rest'], raw['p-ppmd'], raw['p-limg'], raw['p-jvm']))
print('rest+ppmd+jvm+limg', h(raw['p-rest'], raw['p-ppmd'], raw['p-jvm'], raw['p-limg']))
b = lambda n: open(W + r'\b70-chunks\%s.bin' % n, 'rb').read()
limg = raw['p-limg']
print('b70 rest+ppmd+limg', h(b('p-rest'), b('p-ppmd'), limg))
print('b70 rest+ppmd+limg+jvm', h(b('p-rest'), b('p-ppmd'), limg, b('p-jvm')))
print('b70 rest+ppmd+jvm+limg', h(b('p-rest'), b('p-ppmd'), b('p-jvm'), limg))

