"""metas.py : print cache key, version and engine hashes of each Webcraft page found (b93-2x builds + Desktop)."""
import re, glob, json, html
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
fs = sorted(glob.glob(H + r'\B*-b93-*\build\*.html') + glob.glob(H + r'\B*-b93-*\p*\*.html')) + sorted(glob.glob(r'C:\Users\JJ\Desktop\Webcraft\*.html'))
for f in fs:
    d = open(f, 'rb').read(400000)
    ms = dict((a.decode(), html.unescape(b.decode())) for a, b in re.findall(rb'<meta name="([^"]+)" content="([^"]*)"', d))
    oh = ms.get('webcraft-ota-hashes') or '{}'
    try:
        oh = json.loads(oh)
    except Exception:
        oh = {}
    short = {k: (str(v)[:12]) for k, v in oh.items() if 'jvm' in k or 'translator' in k or 'bridge' in k}
    print(f.replace(H, 'H').replace(r'C:\Users\JJ\Desktop\Webcraft', 'DESK'), '|', ms.get('minecraft-cache-key'), '|', ms.get('webcraft-version'), '|', short)
