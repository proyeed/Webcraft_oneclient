"""Temporary diagnostic recipes (not delivered): how engine-backed java.util.zip.ZipFile objects reach mods.
Lines start with '[mods] [b3-zipdiag]' and go to console.error so the test driver prints them."""
import json, os
H = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = []
LOG = 'console.error("[mods] [b3-zipdiag] "+'
def once(key, n=6):
    return '(globalThis.%s=(globalThis.%s|0)+1)<=%d' % (key, key, n)
# 1. method resolution on an engine object whose call names ZipFile/ZipEntry (before the lacks check)
a1 = 'if("object"==typeof n&&void 0!==n.__e&&null!==t._engine&&(t._engine.lacks(n,i+a.d),'
d1 = ('if("object"==typeof n&&void 0!==n.__e&&/zip\\/Zip/.test(String(r.name)+String(a.o))&&' + once('__wcZd1', 8) + '){try{var P=Object.getPrototypeOf(n)||{};'
      + LOG + '"lacks cls="+r.name+" owner="+a.o+" call="+i+a.d+" ncls="+n.__cls+" as="+n.__wcAs+" arg="+(n.__wcZipArg&&(n.__wcZipArg.__cls||typeof n.__wcZipArg))'
      '+" own="+Object.keys(n).join(",")+" proto="+Object.getOwnPropertyNames(P).slice(0,50).join(","))}catch(x){' + LOG + '"err1 "+x)}}')
R.append(dict(id='b3-debug-lacks', target='jvm:js_translator.js', anchor=a1, replacement=d1 + a1))
# 2. every instanceof/cast test against ZipFile/ZipEntry
a2 = 'isInstanceOf(t,e){if(null==t)return!1;var a=this.resolveClassName(e);if(a===ac)return!0;'
d2 = (a2 + 'if(/zip\\/Zip(File|Entry)$/.test(a)&&' + once('__wcZd2', 8) + '){try{' + LOG + '"instanceof "+a+" cls="+this._getClassName(t)+" as="+t.__wcAs+" e="+(void 0!==t.__e))}catch(x){}}')
R.append(dict(id='b3-debug-instanceof', target='jvm:js_translator.js', anchor=a2, replacement=d2))
# 3. engine allocations for ZipFile
a3 = 'var e=this._engine.allocFor(i);if(null!==e)'
d3 = ('/zip\\/ZipFile$/.test(i.name)&&' + once('__wcZd3', 4) + '&&' + LOG + '"allocFor "+i.name+" engine="+(null!==this._engine.allocFor(i)));' + a3)
R.append(dict(id='b3-debug-alloc', target='jvm:js_translator.js', anchor=a3, replacement=d3))
os.makedirs(os.path.join(H, 'recipes-debug'), exist_ok=True)
json.dump(R, open(os.path.join(H, 'recipes-debug', 'zipdiag.json'), 'w', encoding='utf-8'), indent=1)
print('ok', len(R))
