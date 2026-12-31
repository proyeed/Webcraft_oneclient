import json, urllib.request, hashlib, os, sys
W = os.path.dirname(os.path.abspath(__file__)); B = os.path.dirname(W)
man = json.load(open(os.path.join(B, 'ota', 'manifest-b88.json')))
pay = json.loads(man['payload'])
assert pay['version'] == '26.3.3-beta.88', pay['version']
out = os.path.join(B, 'ota', 'b88-chunks'); os.makedirs(out, exist_ok=True)
for cid, c in pay['variants']['sound']['chunks'].items():
    dst = os.path.join(out, cid + '.bin')
    if os.path.exists(dst) and hashlib.sha256(open(dst, 'rb').read()).hexdigest() == c['sha256']:
        print('have', cid); continue
    req = urllib.request.Request('https://chiikabu.moe/dl/ota/' + c['path'], headers={'User-Agent': 'Mozilla/5.0'})
    data = urllib.request.urlopen(req, timeout=600).read()
    assert len(data) == c['size'] and hashlib.sha256(data).hexdigest() == c['sha256'], cid
    open(dst, 'wb').write(data); print('got', cid, len(data), flush=True)
print('ALL OK')
