r"""PX1: write ports\PX1-CIOEngine-websocket.json (same format as NET1's port) from the jar's CIOEngine and
work\out's PX1-ported one; check reapply.load_ports reads it and that its net1$ methods equal NET1's port's
(javap -c -p text of each net1$ method, constant-pool indexes stripped)."""
import base64, hashlib, json, os, re, subprocess, sys, tempfile, zipfile
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
P = os.path.join(H, 'PX1-polyplus-proxy')
sys.path.insert(0, os.path.join(H, 'B90-beta90', 'tools'))
import reapply  # noqa: E402
C = 'org/polyfrost/polyplus/libs/ktor/client/engine/cio/CIOEngine.class'
o = zipfile.ZipFile(r'C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\polyplus-2.4.1+26.2.jar').read(C)
p = open(os.path.join(P, 'work', 'out', C.replace('/', os.sep)), 'rb').read()
name = ("PolyPlus PX1: Ktor CIOEngine WebSocket upgrades go through the browser WebSocket to JJ's PX1 proxy (native webcraft/net/BrowserWs, "
        "recipe 720), which opens the upstream WebSocket with Ktor's own request headers (Authorization: Bearer ...); 101 -> Ktor RawWebSocketCommon "
        "over byte channels, any other status -> Ktor's own handshake exception. Plain HTTP keeps NET1's browser fetch() path (net1$execute, "
        "unchanged). Supersedes NET1-CIOEngine-browser-fetch (same original class; this port must be loaded first)")
os.makedirs(os.path.join(P, 'ports'), exist_ok=True)
fn = os.path.join(P, 'ports', 'PX1-CIOEngine-websocket.json')
json.dump({'name': name, 'original': base64.b64encode(o).decode(), 'ported': base64.b64encode(p).decode(), 'length': len(o)}, open(fn, 'w'))
print(fn, os.path.getsize(fn), 'bytes, sha256', hashlib.sha256(open(fn, 'rb').read()).hexdigest().upper())
print('original', len(o), hashlib.sha256(o).hexdigest().upper(), '; ported', len(p), hashlib.sha256(p).hexdigest().upper())
print('load_ports:', len(reapply.load_ports([os.path.join(P, 'ports')])), 'entry(ies)')
net1 = json.load(open(os.path.join(H, 'NET1-polyplus-connection', 'ports', 'NET1-CIOEngine-browser-fetch.json')))
print('same original as NET1 port:', base64.b64decode(net1['original']) == o)
def methods(cls_bytes):
    d = tempfile.mkdtemp(); f = os.path.join(d, 'CIOEngine.class'); open(f, 'wb').write(cls_bytes)
    t = subprocess.run(['javap', '-c', '-p', f], capture_output=True, text=True).stdout
    out, cur = {}, None
    for line in t.split('\n'):
        if line.startswith('  ') and not line.startswith('   ') and line.rstrip().endswith(';') and '(' in line:
            m = re.search(r'(net1\$\w+)\(', line); cur = m.group(1) + line[line.index('('):] if m else None
            if cur: out[cur] = []
        elif cur and line.startswith('    '):
            out[cur].append(re.sub(r'#\d+(,\s*\d+)?', '#', line.split('//')[0]).strip() + ' ' + (line.split('//')[1].strip() if '//' in line else ''))
    return out
a, b = methods(base64.b64decode(net1['ported'])), methods(p)
print('net1$ methods: NET1 port', len(a), 'PX1 port', len(b), 'identical bytecode text:', a == b)
