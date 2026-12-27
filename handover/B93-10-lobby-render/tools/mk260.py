"""Generate B93-10-lobby-render\\recipes\\260-B93-10-bundle-awt-standins.json and check its anchor on b93-9."""
import json, os, base64, hashlib
HO = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
H = HO + r'\B93-10-lobby-render'
JAR = HO + r'\P1-preview\webcraft-awt-standins.jar'
jb = open(JAR, 'rb').read()
sha = hashlib.sha256(jb).hexdigest().upper()
assert sha.startswith('2DEB14B3'), sha
b64 = base64.b64encode(jb).decode()

# modFiles (beta.93 `storedMods` -> the list of installed, switched-on jars, then sorted). Anchor = the sort + _installed tail.
ANCHOR = 'L.sort(function(e,t){return e.filename<t.filename?-1:e.filename>t.filename?1:0});try{Object.defineProperty(L,"_installed",{value:p,enumerable:!1,configurable:!0})}catch(e){}return L}'
ADD = ('(function(){try{if(!L.length)return;var F="webcraft-awt-standins.jar";'
       'if(L.some(function(x){return/^webcraft[-_]awt[-_]stand-?ins/i.test(String(x.filename||""))})||p.has(F)&&!L.some(function(x){return x.filename===F}))return;'
       'var s="' + b64 + '",a=atob(s),u=new Uint8Array(a.length);for(var i=0;i<a.length;i++)u[i]=a.charCodeAt(i);'
       'L.push({filename:F,bytes:u});p.add(F);'
       'globalThis.__b9310Said||(globalThis.__b9310Said=1,"undefined"!=typeof console&&console.info&&console.info("[B93-10] Webcraft AWT stand-ins (webcraft-awt-standins.jar, sha256 ' + sha[:16] + '..., ' + str(len(jb)) + ' bytes) come with this build: PolyPlus\'s ported holder classes (webcraft/compat/statics/*, PolyPlusStatics) and the java.awt classes PolyCompose uses are in it"))'
       '}catch(e){"undefined"!=typeof console&&console.warn&&console.warn("[B93-10] could not add the AWT stand-ins: "+e)}})();')
rec = [{"id": "B93-10-bundle-awt-standins", "target": "jvm:js_translator.js", "anchor": ANCHOR,
        "replacement": ADD + ANCHOR, "count": 1}]
os.makedirs(H + r'\recipes', exist_ok=True)
p = H + r'\recipes\260-B93-10-bundle-awt-standins.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('wrote', p, os.path.getsize(p), 'jar sha256', sha)
for k in ('x9', 'x9L'):
    s = open(HO + r'\B93-9-alttab\%s\jvm\js_translator.js' % k, encoding='utf-8', errors='replace').read()
    print(k, 'anchor x%d' % s.count(ANCHOR), 'holder-port mentions', s.count('webcraft/compat/statics/MixinPauseRenderer'))
