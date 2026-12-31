"""Recipe 340 (MSA1): mods see the signed-in Microsoft account's real UUID.

Webcraft's mod bridge (jvm:js_bridge.js) builds the UUID that mods read from the name alone:
nameUUIDFromBytes("OfflinePlayer:"+name), even after a Microsoft sign-in. So PolyPlus, OneConfig and every
other mod got the offline UUID for the real name. Recipe 340 asks Webcraft's own sealed vault
(globalThis.__webcraftAuthVault.getPublicProfile(): linked, username, uuid; no token) at the 4 places that
make the local player's UUID: Minecraft.getUser().getProfileId() (both User classes), Minecraft.getGameProfile()
and the local player's getUUID(). When the vault is linked and its name is the player's name, the real UUID is
used; otherwise the offline UUID is made exactly as before, so the offline "Player" is unchanged.
Tokens stay redacted: getAccessToken() and the vault's token checks are not touched.
"""
import json, os, sys
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
OUT = H + r'\MSA1-microsoft-login\recipes\340-MSA1-account-uuid-for-mods.json'

# helper used inline at each site (scope-safe: no new global name, no minified name it depends on)
HELP = ('((msa1S,msa1N)=>{try{var msa1V=globalThis.__webcraftAuthVault,msa1P=msa1V&&"function"==typeof msa1V.getPublicProfile'
        '?msa1V.getPublicProfile():null;if(!(msa1P&&msa1P.linked&&msa1P.uuid&&msa1P.username===msa1N&&"function"==typeof msa1S.fromString))'
        'return null;var msa1U=msa1S.fromString(String(msa1P.uuid));globalThis.__msa1UuidLogged||(globalThis.__msa1UuidLogged=1,'
        'console.info("[MSA1] mods see the signed-in account "+msa1N+" ("+msa1P.uuid+", "+msa1P.authMode+")"));return msa1U}catch(msa1E){return null}})')

OFF = 'staticMethods.nameUUIDFromBytes(sg.encodeUtf8("OfflinePlayer:"+'
SITES = [
    ("user", 'getProfileId(){return ht[$m+"UUID"].' + OFF + '(ot.getGameState(!1).username||"Player")))}',
     'getProfileId(){var msa1Name=ot.getGameState(!1).username||"Player";return ' + HELP + '(ht[$m+"UUID"].staticMethods,msa1Name)||ht[$m+"UUID"].' + OFF + 'msa1Name))}'),
    ("engine-user", 'getProfileId(){return(e=>l[$m+"UUID"].' + OFF + 'e)))(e())}',
     'getProfileId(){return(e=>' + HELP + '(l[$m+"UUID"].staticMethods,e)||l[$m+"UUID"].' + OFF + 'e)))(e())}'),
    ("local-player", '(t=ht[$m+"UUID"].' + OFF + 'e)),ot._cachedUuidName=e',
     '(t=' + HELP + '(ht[$m+"UUID"].staticMethods,e)||ht[$m+"UUID"].' + OFF + 'e)),ot._cachedUuidName=e'),
    ("game-profile", '(e=ht[$m+"UUID"].' + OFF + 't)),ot._mcGameProfile=',
     '(e=' + HELP + '(ht[$m+"UUID"].staticMethods,t)||ht[$m+"UUID"].' + OFF + 't)),ot._mcGameProfile='),
]
rec = [{"id": "MSA1-340-" + n, "why": __doc__.strip().split("\n")[0] if i == 0 else "MSA1 340: real account UUID at " + n,
        "target": "jvm:js_bridge.js", "anchor": a, "replacement": r, "count": 1} for i, (n, a, r) in enumerate(SITES)]
os.makedirs(os.path.dirname(OUT), exist_ok=True)
json.dump(rec, open(OUT, "w", encoding="utf-8", newline="\n"), indent=1)
print("wrote", OUT, os.path.getsize(OUT))

for label, p in (("stock beta.93", H + r'\B8-b93\x93\jvm\js_bridge.js'), ("built b93-15-lithium", H + r'\B93-15\x15L\jvm\js_bridge.js')):
    s = open(p, encoding="utf-8").read()
    print(label, " ".join("%s x%d" % (n, s.count(a)) for n, a, _ in SITES))
