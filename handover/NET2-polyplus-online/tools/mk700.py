"""NET2: build recipes\\700-NET2-urlconnection-browser-net.json from src\\700-net2-urlconnection.js and check
that every anchor matches exactly once on the b93-32 translators (lithium and plain), then apply the recipe to
copies and write the patched translators to work\\ for node --check and the offline test.
usage: python mk700.py"""
import json, hashlib, sys
from pathlib import Path
N = Path(__file__).resolve().parent.parent
B32 = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src')
SRC = (N / 'src' / '700-net2-urlconnection.js').read_text(encoding='utf-8')
T = 'jvm:js_translator.js'

RA_OLD = 'let ra=function(t){if(t&&t._jarOwner)return ca(sa(t));var a=t?aa(t._raw||t._str||""):null;if(a){if("http"===a.protocol||"https"===a.protocol)throw W(fc+"IOException","Offline sandbox: unreachable remote URL: "+lu(a.raw));'
RA_NEW = SRC + 'let ra=function(t){if(t&&t._jarOwner)return ca(sa(t));var a=t?aa(t._raw||t._str||""):null;if(a){if("http"===a.protocol||"https"===a.protocol)return net2Http.openUrl(t);'

UC_OLD = ('"getInputStream()Ljava/io/InputStream;"(){return ia(this._url,"URLConnection.getInputStream"),ra(this._url)},'
          '"getOutputStream()Ljava/io/OutputStream;"(){return{__cls:fc+"ByteArrayOutputStream",_chunks:[]}},'
          '"getContentLength()I"(){var e;return this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?0|e._bytes.length:-1},'
          '"getContentLengthLong()J"(){var e;return this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?BigInt(e._bytes.length):-1n},'
          '"getContentType()Ljava/lang/String;"(){return"application/octet-stream"},')
UC_NEW = ('"getInputStream()Ljava/io/InputStream;":net2Http.waits(function(){return ia(this._url,"URLConnection.getInputStream"),this._url&&na(this._url)?net2Http.stream(this):ra(this._url)}),'
          '"getOutputStream()Ljava/io/OutputStream;"(){return this._url&&na(this._url)?net2Http.output(this):{__cls:fc+"ByteArrayOutputStream",_chunks:[]}},'
          '"getContentLength()I":net2Http.waits(function(){var e;return this._url&&na(this._url)?net2Http.quiet(this,function(rec){return 0|rec.bytes.length},-1):this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?0|e._bytes.length:-1}),'
          '"getContentLengthLong()J":net2Http.waits(function(){var e;return this._url&&na(this._url)?net2Http.quiet(this,function(rec){return BigInt(rec.bytes.length)},-1n):this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?BigInt(e._bytes.length):-1n}),'
          '"getContentType()Ljava/lang/String;":net2Http.waits(function(){return this._url&&na(this._url)?net2Http.header(this,"content-type"):"application/octet-stream"}),')

HF_OLD = '"getHeaderField(Ljava/lang/String;)Ljava/lang/String;"(e){if(this&&this._responseHeaders&&null!=e){var t=G(e).toLowerCase(),a=nc(this._responseHeaders);for(let e=0;e<a.length;e++)if(a[e].toLowerCase()===t)return this._responseHeaders[a[e]]}return null},"getURL()Ljava/net/URL;"'
HF_NEW = '"getHeaderField(Ljava/lang/String;)Ljava/lang/String;":net2Http.waits(function(e){if(this&&this._url&&na(this._url)&&null!=e)return net2Http.header(this,G(e));if(this&&this._responseHeaders&&null!=e){var t=G(e).toLowerCase(),a=nc(this._responseHeaders);for(let e=0;e<a.length;e++)if(a[e].toLowerCase()===t)return this._responseHeaders[a[e]]}return null}),"getURL()Ljava/net/URL;"'

HU_OLD = ('"getResponseCode()I"(){return 503},"getResponseMessage()Ljava/lang/String;"(){return"Offline"},'
          '"getErrorStream()Ljava/io/InputStream;"(){return{__cls:fc+"ByteArrayInputStream",_bytes:new Uint8Array(0),_pos:0}},'
          '"setInstanceFollowRedirects(Z)V":Ec,"disconnect()V":Ec,'
          '"getContentLengthLong()J"(){var e;return this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?BigInt(e._bytes.length):-1n}}});let la=function')
HU_NEW = ('"getResponseCode()I":net2Http.waits(function(){return net2Http.exchange(this).status}),'
          '"getResponseMessage()Ljava/lang/String;":net2Http.waits(function(){return net2Http.exchange(this).statusText||null}),'
          '"getErrorStream()Ljava/io/InputStream;"(){return net2Http.errorStream(this)},'
          '"setInstanceFollowRedirects(Z)V":Ec,"disconnect()V":Ec,'
          '"getContentLengthLong()J":net2Http.waits(function(){var e;return this._url&&na(this._url)?net2Http.quiet(this,function(rec){return BigInt(rec.bytes.length)},-1n):this._url&&!na(this._url)&&(e=ra(this._url))&&e._bytes?BigInt(e._bytes.length):-1n})}});let la=function')

OS_OLD = '"openStream()Ljava/io/InputStream;"(){return ia(this,"URL.openStream"),"jar"===this._protocol?ca(sa(this)):ra(this)}'
OS_NEW = '"openStream()Ljava/io/InputStream;":net2Http.waits(function(){return ia(this,"URL.openStream"),"jar"===this._protocol?ca(sa(this)):ra(this)})'

WHY = 'NET2: http(s) URLConnection/HttpURLConnection/URL.openStream use the browser network (fetch on a background fiber with the runtime yield, synchronous XHR elsewhere) instead of the Offline-sandbox IOException and the fixed HTTP 503. ia() auth-domain guard first. OneConfig NetworkUtils (sounds, CrashData, VanillaHUD, third-party categories) and every other URLConnection mod.'
entries = [
    {'id': 'NET2-700-a-helper-and-openstream-ra', 'why': WHY + ' Part a: net2Http helper before ra(); ra() sends http(s) through it.', 'target': T, 'anchor': RA_OLD, 'replacement': RA_NEW},
    {'id': 'NET2-700-b-urlconnection-body', 'why': 'NET2 part b: URLConnection getInputStream/getOutputStream/getContentLength(Long)/getContentType for http(s).', 'target': T, 'anchor': UC_OLD, 'replacement': UC_NEW},
    {'id': 'NET2-700-c-urlconnection-header', 'why': 'NET2 part c: URLConnection.getHeaderField for http(s) waits for the response headers.', 'target': T, 'anchor': HF_OLD, 'replacement': HF_NEW},
    {'id': 'NET2-700-d-httpurlconnection-status', 'why': 'NET2 part d: HttpURLConnection getResponseCode/getResponseMessage/getErrorStream/getContentLengthLong give the real answer, not 503 "Offline".', 'target': T, 'anchor': HU_OLD, 'replacement': HU_NEW},
    {'id': 'NET2-700-e-url-openstream-waits', 'why': 'NET2 part e: URL.openStream is marked __waits so a background-fiber caller waits instead of blocking the page.', 'target': T, 'anchor': OS_OLD, 'replacement': OS_NEW},
]
out = N / 'recipes' / '700-NET2-urlconnection-browser-net.json'
out.write_text(json.dumps(entries, indent=1, ensure_ascii=True) + '\n', encoding='utf-8')
print('wrote', out, out.stat().st_size, 'bytes sha256', hashlib.sha256(out.read_bytes()).hexdigest().upper())
ok = True
for tag in ('b32L', 'b32P'):
    s = (B32 / tag / 'jvm_js_translator.js').read_text(encoding='utf-8')
    for e in entries:
        c = s.count(e['anchor'])
        print(tag, e['id'], 'anchor count', c)
        if c != 1: ok = False; continue
        s = s.replace(e['anchor'], e['replacement'])
    if 'Offline sandbox: unreachable remote URL' in s: print(tag, 'still has Offline sandbox text'); ok = False
    (N / 'work' / f'translator-{tag}-700.js').write_text(s, encoding='utf-8')
print('ALL ANCHORS x1' if ok else 'ANCHOR PROBLEM'); sys.exit(0 if ok else 1)
