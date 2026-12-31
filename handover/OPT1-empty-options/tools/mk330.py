r"""Writes OPT1 recipes 330 (translator: engine Gson.toJson(JsonElement) for mods) and 331 (boot:4 [OPT1] line).
usage: python mk330.py   (writes ..\recipes\330-OPT1-gson-tojson-jsonelement.json, 331-OPT1-options-line.json)"""
import json, os
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'recipes'); os.makedirs(D, exist_ok=True)

# The shared answer. `this` is the translator. Gson.toJson(JsonElement) on desktop:
#   StringWriter + gson.newJsonWriter (htmlSafe=true for new Gson()) + Streams.write(element).
# The engine table has JsonElement.toString() (Streams.write into a plain JsonWriter, same token output) but no Gson
# class, so the answer is JsonElement.toString() plus Gson's html-safe escapes. Those five characters cannot appear
# outside string literals in JSON text, so replacing them everywhere equals JsonWriter's in-string escaping.
# shortcut: a JsonObject member whose value is JsonNull is kept as "k":null (new Gson() drops it, serializeNulls=false),
# and NaN/Infinity are written instead of throwing; no OptionInstance codec in the pack makes either, upgrade if one does.
GAP = (
 '_wcGsonGap(n,c,sig){'
 'if("toJson(Lcom/google/gson/JsonElement;)Ljava/lang/String;"!==sig||null==n||"object"!=typeof n||void 0===n.__e'
 '||"com/google/gson/Gson"!==c&&"com.google.gson.Gson"!==c)return null;'
 'var T=this;return function(el){'
 'if(null==el)return"null";'
 'var s=null;try{s=T.invokeVirtual(el,"toString","()Ljava/lang/String;",[])}catch(x){s=null}'
 'if("string"!=typeof s||0===s.indexOf("[Stub:")){'
 'var p=null;try{p=T.invokeVirtual(el,"isJsonPrimitive","()Z",[])?T.invokeVirtual(el,"getAsJsonPrimitive","()Lcom/google/gson/JsonPrimitive;",[]):null}catch(x){p=null}'
 'if(null==p)throw T.makeException("java/lang/IllegalStateException","[OPT1] no JsonElement.toString on the engine for Gson.toJson");'
 'var v=T.invokeVirtual(p,"getAsString","()Ljava/lang/String;",[]);'
 's=T.invokeVirtual(p,"isString","()Z",[])?JSON.stringify(String(v)).replace(/[\\u2028\\u2029]/g,function(ch){return"\\\\u"+ch.charCodeAt(0).toString(16)}):String(v)}'
 's=s.replace(/[<>&=\']/g,function(ch){return"\\\\u00"+ch.charCodeAt(0).toString(16)});'
 'globalThis.__opt1Gson||(globalThis.__opt1Gson=1,console.info("[OPT1] engine Gson.toJson(JsonElement) for mods answered by JsonElement.toString with Gson html-safe escapes (first value "+s+")"));'
 'return s}},'
)

R330 = [
 {"id": "OPT1-330a-resolver-gson-tojson", "target": "jvm:js_translator.js", "count": 1,
  "_note": "Inline-cache resolver: before the lacks line, answer engine Gson.toJson(JsonElement) (Options$3.lambda$process$1 wrote 'key:' with an empty value for every OptionInstance because the stub returned \"\").",
  "anchor": 'var zv=t._wcZipView(n,i+a.d);if(zv)return Ba.kind=2,Ba.jsFn=zv,Ba}if("object"==typeof n&&void 0!==n.__e&&null!==t._engine&&(t._engine.lacks(n,i+a.d),',
  "replacement": 'var zv=t._wcZipView(n,i+a.d);if(zv)return Ba.kind=2,Ba.jsFn=zv,Ba}var gv=t._wcGsonGap(n,r.name,i+a.d);if(gv)return Ba.kind=2,Ba.jsFn=gv,Ba;if("object"==typeof n&&void 0!==n.__e&&null!==t._engine&&(t._engine.lacks(n,i+a.d),'},
 {"id": "OPT1-330b-stubreturn-gson-tojson", "target": "jvm:js_translator.js", "count": 1,
  "_note": "Adds translator method _wcGsonGap and asks it first in _stubReturn (interpreter, method handle and lambda paths). Must apply after P90-197b.",
  "anchor": '_stubReturn(e,t,a,n,r){if("<init>"!==a){var i="string"==typeof n?n:"()V",l=t+"."+a+i;if(null!=e&&"object"==typeof e&&void 0!==e.__e&&("java/util/zip/ZipFile"===e.__wcAs',
  "replacement": GAP + '_stubReturn(e,t,a,n,r){if("<init>"!==a){var i="string"==typeof n?n:"()V",l=t+"."+a+i;var gv0=this._wcGsonGap(e,t,a+i);if(gv0)return gv0.apply(e,r||[]);if(null!=e&&"object"==typeof e&&void 0!==e.__e&&("java/util/zip/ZipFile"===e.__wcAs'},
]

# [OPT1] options.txt: N lines, M empty values (source). Reads the same localStorage key OptionsStorage uses.
LINE = (
 '(function(){try{var k="mc:/options.txt";function say(src,v){if(null==v){console.info("[OPT1] options.txt: 0 lines, 0 empty values ("+src+", nothing stored)");return}'
 'var ls=String(v).split(/\\r?\\n/).filter(function(x){return x.length>0}),e=[];'
 'for(var j=0;j<ls.length;j++){var c=ls[j].indexOf(":");c>=0&&c===ls[j].length-1&&e.push(ls[j].slice(0,c))}'
 'console.info("[OPT1] options.txt: "+ls.length+" lines, "+e.length+" empty values ("+src+")");'
 'e.length&&console.info("[OPT1] empty keys: "+e.slice(0,12).join(", ")+(e.length>12?" ... (+"+(e.length-12)+")":""))}'
 'say("localStorage "+k+" at page open",window.localStorage.getItem(k));'
 'var o=Storage.prototype.setItem;Storage.prototype.setItem=function(a,b){var r=o.apply(this,arguments);try{a===k&&this===window.localStorage&&say("saved to localStorage "+k,b)}catch(x){}return r}'
 '}catch(x){}})();'
)
R331 = [{"id": "OPT1-331-options-line", "target": "boot:4", "count": 1,
  "_note": "Console line at page open and on each options.txt save. Must apply after S8-213 (anchors on its first text). Values pass through unchanged.",
  "anchor": '(function(){try{var __s8k="mc:/options.txt"',
  "replacement": LINE + '(function(){try{var __s8k="mc:/options.txt"'}]

for name, r in (('330-OPT1-gson-tojson-jsonelement.json', R330), ('331-OPT1-options-line.json', R331)):
    open(os.path.join(D, name), 'w', encoding='utf-8').write(json.dumps(r, indent=1))
    print('wrote', name)
open(os.path.join(D, '..', 'tools', 'gap.js'), 'w', encoding='utf-8').write('module.exports={GAP:' + json.dumps(GAP) + ',LINE:' + json.dumps(LINE) + '};\n')
