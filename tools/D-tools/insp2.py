import re, mmap, hashlib, base64, json, html, sys, types
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work'
sys.path.insert(0, W + r'\webcraft-cap')
m = types.ModuleType('build_xz_decoder'); m.build = None; sys.modules[m.__name__] = m
import minecraft_xz as x
P = W + r'\webcraft-D\webcraft-26.3.3-beta.69.html'
f = open(P, 'rb'); mm = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
h = json.loads(html.unescape(re.search(rb'name="webcraft-ota-hashes" content="([^"]+)"', mm).group(1).decode()))
man = json.loads(json.load(open(W + r'\webcraft-D\ota-manifest.json'))['payload'])['variants']['sound']
for mt in re.finditer(rb'<script[^>]*id="([^"]+)"([^>]*)>', mm):
    cid = mt.group(1).decode(); end = mm.find(b'</script>', mt.end()); body = mm[mt.end():end]
    enc = re.search(rb'data-enc="([^"]+)"', mt.group(0)); enc = enc.group(1).decode() if enc else 'none'
    if enc == 'uutf4': raw = x.uutf4_html_decode(body.decode())
    elif enc == 'b64': raw = base64.b64decode(body)
    else: raw = body
    sha = hashlib.sha256(raw).hexdigest()
    c = man['chunks'].get(cid, {})
    print(cid, enc, len(raw), 'meta', h.get(cid, '-')[:12], 'raw', sha[:12], '| b70', c.get('enc'), c.get('size'), c.get('sha256', '')[:12], 'SAME' if c.get('sha256') == sha else 'DIFF')
print(set(h) - set(man['chunks']), set(man['chunks']) - set(h))
