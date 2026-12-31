import json, urllib.request, hashlib, os
W = r'\\?\C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-D'
man = json.load(open(W + r'\ota-manifest.json'))
pay = json.loads(man['payload'])
out = W + r'\b70-chunks'; os.makedirs(out, exist_ok=True)
for cid, c in pay['variants']['sound']['chunks'].items():
    dst = os.path.join(out, cid + '.bin')
    if os.path.exists(dst) and hashlib.sha256(open(dst, 'rb').read()).hexdigest() == c['sha256']:
        print('have', cid); continue
    if cid in ('p-sfx', 'p-lang', 'p-limg', 'p-engine-mixins', 'p-engine-fabric', 'p-engine-intermediary'):
        print('skip (same as b69?)', cid); continue
    req = urllib.request.Request('https://chiikabu.moe/dl/ota/' + c['path'], headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=300).read()
    assert len(data) == c['size'] and hashlib.sha256(data).hexdigest() == c['sha256'], cid
    open(dst, 'wb').write(data); print('got', cid, len(data))
