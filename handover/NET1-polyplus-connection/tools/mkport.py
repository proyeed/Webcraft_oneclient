r"""NET1: write ports\NET1-CIOEngine-browser-fetch.json from the jar's CIOEngine and work\out's ported one,
then check: reapply.load_ports reads it; no other port JSON under handover\ has the same original class;
no recipe/translator already defines webcraft/net/BrowserFetch."""
import base64, glob, hashlib, json, os, sys, zipfile
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
N = os.path.join(H, 'NET1-polyplus-connection')
sys.path.insert(0, os.path.join(H, 'B90-beta90', 'tools'))
import reapply  # noqa: E402
C = 'org/polyfrost/polyplus/libs/ktor/client/engine/cio/CIOEngine.class'
o = zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar').read(C)
p = open(os.path.join(N, 'work', 'out', C.replace('/', os.sep)), 'rb').read()
name = ("PolyPlus NET1: Ktor CIOEngine.execute sends the request through the browser's fetch() (native webcraft/net/BrowserFetch, "
        "recipe 280) instead of a java.nio SocketChannel, which a browser page does not have (Webcraft's openSocketChannel() "
        "gave null, so tcpConnect threw 'Cannot invoke java/io/Closeable.close()V on null'); same URL, method, Ktor-merged headers "
        "and body; WebSocket upgrades fail with the server's real limit (browser WebSocket cannot send Authorization)")
os.makedirs(os.path.join(N, 'ports'), exist_ok=True)
fn = os.path.join(N, 'ports', 'NET1-CIOEngine-browser-fetch.json')
json.dump({'name': name, 'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o)}, open(fn, 'w'))
print(fn, os.path.getsize(fn), 'bytes; original', len(o), hashlib.sha256(o).hexdigest().upper(), '; ported', len(p), hashlib.sha256(p).hexdigest().upper())
ents = reapply.load_ports([os.path.join(N, 'ports')])
print('load_ports:', len(ents), 'entry(ies)')
same = []
for f in glob.glob(os.path.join(H, '**', 'ports', '**', '*.json'), recursive=True):
    if f.startswith(N): continue
    try: d = json.load(open(f, encoding='utf-8'))
    except Exception: continue
    for e in (d if isinstance(d, list) else [d]):
        if isinstance(e, dict) and e.get('original') and base64.b64decode(e['original']) == o: same.append(f)
print('other port files with the same original CIOEngine:', same or 'none')
hits = [f for f in glob.glob(os.path.join(H, '**', 'recipes*', '*.json'), recursive=True)
        if not f.startswith(N) and 'webcraft/net/BrowserFetch' in open(f, encoding='utf-8', errors='replace').read()]
print('other recipes naming webcraft/net/BrowserFetch:', hits or 'none')
t = open(os.path.join(H, 'B93-11', 'x11L', 'jvm', 'js_translator.js'), encoding='utf-8').read()
print('built b93-11-lithium translator already has webcraft/net/ classes:', t.count('"webcraft/net/'))
