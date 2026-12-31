"""PX1: write recipes\\720-PX1-proxy-translator.json and recipes\\721-PX1-proxy-vault.json, check every anchor occurs
exactly once in b93-32's dumped translators (B32\\src\\b32L|b32P) and vault inline scripts (work\\b32L|b32P\\inline_0.js),
and write the patched copies to work\\ for node --check and the offline tests.  usage: python mk720.py"""
import json, hashlib, sys
from pathlib import Path
P = Path(__file__).resolve().parent.parent
B32 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src')
WS = (P / 'src' / '720-browser-ws.js').read_text(encoding='utf-8')
T, V = 'jvm:js_translator.js', 'inline:webcraft-auth-vault-v1'

tr = [
    {'id': 'PX1-720-a-browser-ws-native', 'target': T,
     'why': "PX1: px1Cfg() (the one configured proxy, localStorage webcraft.px1.proxy) and the native class webcraft/net/BrowserWs (browser WebSocket to the proxy's /fwd/ws, which opens the upstream WebSocket with Ktor's Authorization header), used by the PX1 port of PolyPlus's Ktor CIOEngine. Inserted before NET1's BrowserFetch in the same scope; ia() guard first.",
     'anchor': '};Y("webcraft/net/BrowserFetch",{staticMethods:(function(){',
     'replacement': '};' + WS + 'Y("webcraft/net/BrowserFetch",{staticMethods:(function(){'},
    {'id': 'PX1-720-b-forward-to-proxy', 'target': T,
     'why': "PX1: PP2 363's Polyfrost forward goes to the configured PX1 proxy's /fwd when one is set (any device, no local relay); the localhost relay forward stays as it was otherwise.",
     'anchor': 'if(!/^http:\\/\\/(?:127\\.0\\.0\\.1|localhost|\\[::1\\]):\\d+\\/fwd$/i.test(pp2Fw))return globalThis.fetch(pp2Url,pp2Init);',
     'replacement': 'var px1C=px1Cfg();px1C&&(pp2Fw=px1C.fwd);if(!px1C&&!/^http:\\/\\/(?:127\\.0\\.0\\.1|localhost|\\[::1\\]):\\d+\\/fwd$/i.test(pp2Fw))return globalThis.fetch(pp2Url,pp2Init);'},
    {'id': 'PX1-720-c-forward-key', 'target': T,
     'why': 'PX1: the forward request to the PX1 proxy carries the per-deploy key (x-relay-key).',
     'anchor': 'return globalThis.fetch(pp2Fw,{method:"POST",headers:{"Content-Type":"application/json"},',
     'replacement': 'return globalThis.fetch(pp2Fw,{method:"POST",headers:px1C?{"Content-Type":"application/json","x-relay-key":px1C.key}:{"Content-Type":"application/json"},'},
]

INGEST = ('/* PX1 (recipe 721): JJ sets his proxy without a rebuild by opening the page once with '
          '#px1=https://<worker host>/?key=<PX1_KEY> (or #px1= to remove it). It is stored in localStorage '
          '"webcraft.px1.proxy" and removed from the address bar; the key is never printed. */\n'
          '(function(){try{var px1H=String(location.hash||""),px1M=/[#&]px1=([^&]*)/.exec(px1H);if(!px1M)return;'
          'var px1V=decodeURIComponent(px1M[1]).trim();px1V?localStorage.setItem("webcraft.px1.proxy",px1V):localStorage.removeItem("webcraft.px1.proxy");'
          'var px1R=px1H.replace(/[#&]px1=[^&]*/,"").replace(/^&/,"#");history.replaceState(null,"",location.pathname+location.search+(px1R&&"#"!==px1R?px1R:""));'
          'console.info("[PX1] proxy "+(px1V?"set to "+px1V.replace(/[?#].*$/,"")+" (key stored, not shown)":"removed"))}catch(px1E){}})();\n')
SOCK = ('function px1Socket(){var px1V=String(In(y,"webcraft.px1.proxy")||"").trim(),'
        'px1M=/^(https|http):\\/\\/([a-z0-9]([a-z0-9-]*[a-z0-9])?(\\.[a-z0-9]([a-z0-9-]*[a-z0-9])?)*)(:\\d{1,5})?\\/?\\?key=([A-Za-z0-9_-]{24,128})$/i.exec(px1V);'
        'if(!px1M)return"";var px1Ht=px1M[2].toLowerCase(),px1Pl="http"===px1M[1].toLowerCase();'
        'if(px1Pl&&"127.0.0.1"!==px1Ht&&"localhost"!==px1Ht)return"";'
        'return(px1Pl?"ws://":"wss://")+px1Ht+(px1M[6]||"")+"/socket/?token="+px1M[7]}')
va = [
    {'id': 'PX1-721-a-ingest-proxy-setting', 'target': V,
     'why': 'PX1: #px1=<proxy link> on the page URL stores the proxy setting (no rebuild), before the vault guard starts.',
     'anchor': '/* CR1 crash-safe Console log (recipe 370).',
     'replacement': INGEST + '/* CR1 crash-safe Console log (recipe 370).'},
    {'id': 'PX1-721-b-auth-rpc-to-proxy', 'target': V,
     'why': "PX1: when a PX1 proxy is configured, the vault's relay auth RPC (Microsoft device sign-in, session refresh, joins, certificates, skin) goes to that one proxy (wss://<host>/socket/?token=<key>) instead of the selected game relay.",
     'anchor': 'function fi(r,s,e){if(!gr[s])return',
     'replacement': SOCK + 'function fi(r,s,e){var px1S=px1Socket();px1S&&(r=px1S);if(!gr[s])return'},
    {'id': 'PX1-721-c-trust-only-that-proxy', 'target': V,
     'why': "PX1: the vault's relay-URL trust check accepts the configured proxy's host (the URL fi now uses); ws:// stays localhost-only.",
     'anchor': 'return Z(/^relay-\\d{1,3}\\.invalid$/,t)||(e=Yn())&&t===e||',
     'replacement': 'return Z(/^relay-\\d{1,3}\\.invalid$/,t)||!!px1S&&t===qn(px1S).host||(e=Yn())&&t===e||'},
    {'id': 'PX1-721-d-raw-join-without-game-relay', 'target': V,
     'why': "PX1: PP2 360's raw session join (PolyPlus's sign-in) works with the PX1 proxy when no game relay is selected (Chromebook).",
     'anchor': 'var u=In(y,"minecraft_web:relay.selected")||"";if(!u)return G(re({ok:!1,status:0,error:"No Relay selected -- pick the MSA1 relay in Relays"}));',
     'replacement': 'var u=In(y,"minecraft_web:relay.selected")||"";if(!u&&!(u=px1Socket()))return G(re({ok:!1,status:0,error:"No Relay selected -- pick the MSA1 relay in Relays, or set the PX1 proxy"}));'},
]
ok = True
for fn, entries in (('720-PX1-proxy-translator.json', tr), ('721-PX1-proxy-vault.json', va)):
    out = P / 'recipes' / fn
    out.write_text(json.dumps(entries, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
    print('wrote', out.name, out.stat().st_size, 'bytes sha256', hashlib.sha256(out.read_bytes()).hexdigest().upper())
for tag in ('b32L', 'b32P'):
    for src, entries, name in ((B32 / tag / 'jvm_js_translator.js', tr, 'translator'), (P / 'work' / tag / 'inline_0.js', va, 'vault')):
        s = src.read_text(encoding='utf-8')
        for e in entries:
            c = s.count(e['anchor'])
            print(tag, name, e['id'], 'anchor count', c)
            if c != 1: ok = False; continue
            s = s.replace(e['anchor'], e['replacement'])
        (P / 'work' / f'{name}-{tag}-px1.js').write_text(s, encoding='utf-8')
print('ALL ANCHORS x1' if ok else 'ANCHOR PROBLEM'); sys.exit(0 if ok else 1)
