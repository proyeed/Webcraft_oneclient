"""Stock beta.70 HTML = beta.69 HTML + the beta.70 OTA chunks (what Webcraft's own in-place update would load).
usage: build_stock70.py <beta.69 html> <manifest.json> <chunk dir> <out html>"""
import sys, os, json, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from wc import Html

src, manp, cdir, out = sys.argv[1:5]
h = Html(src)
man = json.load(open(manp)); pay = json.loads(man['payload'])
variant = 'sound' if h.meta('minecraft-has-sfx') else 'silent'
v = pay['variants'][variant]
old = h.ota_hashes(); new = dict(old)
for cid, c in v['chunks'].items():
    new[cid] = c['sha256']
    if old.get(cid) == c['sha256']: continue
    data = open(os.path.join(cdir, cid + '.bin'), 'rb').read()
    assert hashlib.sha256(data).hexdigest() == c['sha256']
    h.set_raw(cid, data); print('replaced', cid, len(data))
h.set_meta('webcraft-version', pay['version'])
h.set_meta('minecraft-cache-key', v['cacheKey'])
eng = v['cacheKey'].split('_')[0]
import re
h.set_meta('minecraft-build', re.sub(r'engine [0-9a-f]+', 'engine ' + eng[:12], h.meta('minecraft-build')))
h.set_meta('webcraft-ota-hashes', json.dumps({k: new[k] for k in old}, separators=(',', ':')))
h.write(out)
# self check
c = Html(out)
for cid, ch in v['chunks'].items(): assert hashlib.sha256(c.raw(cid)).hexdigest() == ch['sha256'], cid
c.refresh_hashes(); assert c.meta('minecraft-cache-key') == v['cacheKey'], c.meta('minecraft-cache-key')
print('ok', out, os.path.getsize(out), c.meta('webcraft-version'), c.meta('minecraft-build'))
