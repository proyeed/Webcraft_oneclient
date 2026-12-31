"""PP2 recipes 360-363 from src\\*.js (comment header dropped, lines joined). Prints anchor counts on the stock
beta.93 files and on the built b93-15-lithium files (B93-15\\x15L), where NET1's 280 is already in."""
import json, os, re
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
P = H + r'\PP2-polyplus-login'


def src(name):
    t = open(P + '\\src\\' + name, encoding='utf-8').read()
    t = re.sub(r'^\s*/\*.*?\*/\s*', '', t, count=1, flags=re.S)
    return ''.join(l.strip() if l.startswith(' ') else l.rstrip('\n').rstrip() for l in t.splitlines(True))


VAULT_A = '},enumerable:!0,writable:!1,configurable:!1},signOut:{value:function(){'
JOIN_A = ('lt(Wm+"authlib/minecraft/MinecraftSessionService",{isInterface:!0,methods:{joinServer(){throw wg("bridge_call",'
          '"MinecraftSessionService.joinServer","blocked"),_t.makeException(Ym+"SecurityException","Direct session joinServer blocked")}')
UM_A = ('function um(){var e=hg&&hg.__webcraftAuthGuard;if(e&&"function"==typeof e.getRedactedSessionToken)try{return '
        'String(e.getRedactedSessionToken())}catch(e){}return Pg}')
UM_R = ('function um(){var e=hg&&hg.__webcraftAuthGuard;if(e&&"function"==typeof e.getRedactedSessionToken)try{return '
        'String(e.getRedactedSessionToken())+(function(){try{var pp2P=hg.__webcraftAuthVault.getPublicProfile();'
        'return pp2P&&pp2P.linked&&pp2P.uuidCompact?":"+pp2P.uuidCompact:""}catch(pp2E){return""}})()}catch(e){}return Pg}')
XA_A = 'break}}Xa("com/mojang/blaze3d/platform/TextureUtil"'
XA_R = ('break}}(function(pp2Fn){Xa("net/minecraft/server/Services","sessionService()Lcom/mojang/authlib/minecraft/SessionService;",pp2Fn),'
        'Xa("net/minecraft/server/Services","sessionService()Lcom/mojang/authlib/minecraft/MinecraftSessionService;",pp2Fn)})'
        '(function(e){if("function"!=typeof e._pp2SessionService)throw e.makeException(lc+"SecurityException",'
        '"net/minecraft/server/Services.sessionService is not for mods");return e._pp2SessionService()});'
        'Xa("com/mojang/blaze3d/platform/TextureUtil"')
NET1_A = 'globalThis.fetch(net1Url,init).then(function(resp){'

recipes = {
    '360-PP2-vault-join-raw.json': [{
        "id": "PP2-360-vault-join-raw", "target": "inline:webcraft-auth-vault-v1",
        "why": "PP2: vault joinServerRaw(serverId, uuid) for a mod's own session join (direct, or the sealed relay RPC /auth/join raw); returns only {ok,status,error}",
        "anchor": VAULT_A, "replacement": src('360-vault-join-raw.js'), "count": 1}],
    '361-PP2-bridge-session-join.json': [
        {"id": "PP2-361-session-join", "target": "jvm:js_bridge.js",
         "why": "PP2: MinecraftSessionService.joinServer joins through the vault and parks the calling background fiber until it answers (runtime retry-invoke wait, no loop)",
         "anchor": JOIN_A, "replacement": src('361-bridge-session-join.js'), "count": 1},
        {"id": "PP2-361-token-per-account", "target": "jvm:js_bridge.js",
         "why": "PP2: the redacted token mods see gains ':<uuid>' while an account is linked, so PolyPlus's 'wait for a new token' after an offline rejection ends when JJ signs in (still no secret)",
         "anchor": UM_A, "replacement": UM_R, "count": 1}],
    '362-PP2-services-session-for-mods.json': [{
        "id": "PP2-362-services-session", "target": "jvm:js_translator.js",
        "why": "PP2: mods' Services.sessionService() gets the bridge's session service (recipe 361) instead of 'is not for mods'",
        "anchor": XA_A, "replacement": XA_R, "count": 1}],
    '363-PP2-polyfrost-forward.json': [{
        "id": "PP2-363-polyfrost-forward", "target": "jvm:js_translator.js",
        "why": "PP2: NET1 BrowserFetch sends Polyfrost hosts (no CORS) through the MSA1 relay's allowlisted forward; needs NET1 280 applied first",
        "anchor": NET1_A, "replacement": src('363-polyfrost-forward.js'), "count": 1}],
}
os.makedirs(P + r'\recipes', exist_ok=True)
for name, rec in recipes.items():
    p = P + '\\recipes\\' + name
    json.dump(rec, open(p, 'w', encoding='utf-8', newline='\n'), indent=1)
    print('wrote', name, os.path.getsize(p))

for lab, d in (('stock', H + r'\B8-b93\x93'), ('x15L', H + r'\B93-15\x15L')):
    v = open(d + r'\inline\0.js', encoding='utf-8').read()
    b = open(d + r'\jvm\js_bridge.js', encoding='utf-8').read()
    t = open(d + r'\jvm\js_translator.js', encoding='utf-8').read()
    print(lab, 'vault x%d bridge-join x%d um x%d xa x%d net1 x%d' % (v.count(VAULT_A), b.count(JOIN_A), b.count(UM_A), t.count(XA_A), t.count(NET1_A)))
# other recipe dirs must not use these anchors
hits = []
for root, _, files in os.walk(H):
    if 'PP2-polyplus-login' in root or '\\recipes' not in root + '\\':
        continue
    for f in files:
        if f.endswith('.json'):
            s = open(os.path.join(root, f), encoding='utf-8', errors='replace').read()
            for a in ('joinServer(){throw wg(', 'function um(){', 'Xa("com/mojang/blaze3d/platform/TextureUtil"', 'signOut:{value:function(){', 'globalThis.fetch(net1Url,init)'):
                if a in s: hits.append((os.path.join(root, f), a))
print('other recipes touching these anchors:', hits or 'none')
