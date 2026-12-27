"""Pack xmldom\\out into webcraft-xml-dom.jar and write recipe 272 that brings it with the build (like 260's stand-ins)."""
import json, os, base64, hashlib, zipfile, io
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-12-lobby-avatar'
OUT = H + r'\xmldom\out'
JAR = H + r'\webcraft-xml-dom.jar'
fmj = {"schemaVersion": 1, "id": "webcraft_xml_dom", "version": "0.1.0", "name": "Webcraft XML (DOM) stand-in",
       "description": "Pure-Java javax.xml.parsers / org.w3c.dom / org.xml.sax classes over a small XML parser (webcraft.xml.MiniXml). Webcraft's in-browser Java runtime has no javax.xml; PolyCompose's SVG icons and other mods' XML readers use these.",
       "environment": "*", "depends": {}}
buf = io.BytesIO()
with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as z:
    z.writestr(zipfile.ZipInfo('fabric.mod.json', (2026, 12, 27, 0, 0, 0)), json.dumps(fmj, indent=2))
    for root, _, fs in sorted(os.walk(OUT)):
        for f in sorted(fs):
            p = os.path.join(root, f); rel = os.path.relpath(p, OUT).replace(os.sep, '/')
            zi = zipfile.ZipInfo(rel, (2026, 12, 27, 0, 0, 0)); zi.compress_type = zipfile.ZIP_DEFLATED
            z.writestr(zi, open(p, 'rb').read())
jb = buf.getvalue(); open(JAR, 'wb').write(jb)
sha = hashlib.sha256(jb).hexdigest().upper()
b64 = base64.b64encode(jb).decode()
ANCHOR = 'L.sort(function(e,t){return e.filename<t.filename?-1:e.filename>t.filename?1:0});try{Object.defineProperty(L,"_installed",{value:p,enumerable:!1,configurable:!0})}catch(e){}return L}'
ADD = ('(function(){try{if(!L.length)return;var F="webcraft-xml-dom.jar";'
       'if(L.some(function(x){return/^webcraft[-_]xml[-_]dom/i.test(String(x.filename||""))})||p.has(F)&&!L.some(function(x){return x.filename===F}))return;'
       'var a=atob("' + b64 + '"),u=new Uint8Array(a.length);for(var i=0;i<a.length;i++)u[i]=a.charCodeAt(i);'
       'L.push({filename:F,bytes:u});p.add(F);'
       'globalThis.__b9312X||(globalThis.__b9312X=1,"undefined"!=typeof console&&console.info&&console.info("[B93-12] Webcraft XML (DOM) stand-in (webcraft-xml-dom.jar, sha256 ' + sha[:16] + '..., ' + str(len(jb)) + ' bytes) comes with this build: javax.xml.parsers, org.w3c.dom and org.xml.sax for PolyCompose\'s SVG icons and other mods\' XML"))'
       '}catch(e){"undefined"!=typeof console&&console.warn&&console.warn("[B93-12] could not add the XML stand-in: "+e)}})();')
rec = [{"id": "B93-12-bundle-xml-dom", "target": "jvm:js_translator.js", "anchor": ANCHOR, "replacement": ADD + ANCHOR, "count": 1}]
p = H + r'\recipes\272-B93-12-bundle-xml-dom.json'
json.dump(rec, open(p, 'w', encoding='utf-8'), indent=1)
print('jar', JAR, len(jb), sha); print('wrote', p, os.path.getsize(p))
