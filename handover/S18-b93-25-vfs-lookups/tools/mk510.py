"""S18 recipe 510: faster resource-lookup helpers in Webcraft's own bridge code, same answers.
a) translator String.replace(CharSequence,CharSequence): when target and replacement are equal, return the string as is
   (Java gives an equal string; Fabric's ModNioPackResources.getPath does filename.replace("/", "/") on every pack probe).
b) bridge ae() (the /_modjar/<mod>/<rel> parser): remember the last input string and its result (a pure function of the
   string; a fresh object is returned each time). File.exists parses the same path in S() and b() back to back.
c) bridge java.io.File.exists/isFile: the mod-jar part asked "would S() return bytes", which inflated an existing jar entry
   only to test it. It now asks the mod's jar index for the entry (Webcraft's own files.size, no inflate) and falls back to
   S() whenever the index does not know the mod (undefined) or the mod is "minecraft". Same three sources, same order.
Anchors checked x1 against S18\\src\\s17L (b93-25-lithium + S17 recipe 500). Writes S18\\recipes\\510-S18-lookup-fast-paths.json."""
import json, os
S18 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S18-b93-25-vfs-lookups'
src = os.path.join(S18, 'src', 's17L')
tr = open(os.path.join(src, 'jvm_js_translator.js'), encoding='utf-8').read()
br = open(os.path.join(src, 'jvm_js_bridge.js'), encoding='utf-8').read()
R = []
def add(id, target, s, anchor, repl):
    n = s.count(anchor); assert n == 1, (id, n); R.append(dict(id=id, target=target, anchor=anchor, replacement=repl)); print('ok x1', id)
LOG = ('globalThis.__s18once||(globalThis.__s18once=1,console.info("[S18] resource lookups: String.replace same-text fast path, '
       '/_modjar/ path parse remembered, File.exists asks the jar index instead of reading the entry"));')
a = 'ee=function(e,t){if(null==e||null==t)throw l();var a=S(this),e=I(e),n=I(t);if(0!==e.length)'
add('S18-510a-replace-same-text', 'jvm:js_translator.js', tr, a,
    'ee=function(e,t){if(null==e||null==t)throw l();var a=S(this),e=I(e),n=I(t);if(e===n)return a;if(0!==e.length)')
a = 'function ae(e){var t,r;return e&&0===e.indexOf("/_modjar/")&&(r=0<=(t=(e=e.slice(9)).indexOf("/"))?e.slice(0,t):e,e=0<=t?e.slice(t+1):"",r)?{modId:r,rel:e.replace(/^\\/+|\\/+$/g,"")}:null}'
add('S18-510b-modjar-parse-last', 'jvm:js_bridge.js', br, a,
    'function ae(e){var v,k=e;if("string"==typeof k&&k===ae.__k)return(v=ae.__v)&&"object"==typeof v?{modId:v.modId,rel:v.rel}:v;'
    'var t,r,o=e&&0===e.indexOf("/_modjar/")&&(r=0<=(t=(e=e.slice(9)).indexOf("/"))?e.slice(0,t):e,e=0<=t?e.slice(t+1):"",r)?{modId:r,rel:e.replace(/^\\/+|\\/+$/g,"")}:null;'
    '"string"==typeof k&&(ae.__k=k,ae.__v=o&&"object"==typeof o?{modId:o.modId,rel:o.rel}:o);return o}')
a = 'function b(e){var t=ae(e);if(t&&C){if(!t.rel)return!0;if(C._modFiles){'
add('S18-510c1-jar-index-presence', 'jvm:js_bridge.js', br, a,
    # same answer as !!S(e): S() returns C._modFiles.read(...) whenever that is not undefined; read is non-null exactly when
    # the entry (or synthesized entry) exists, which is when size >= 0. size never inflates.
    'function __s18has(e){var t=ae(e);if(t&&t.rel&&C&&C._modFiles&&"minecraft"!==t.modId&&"function"==typeof C._modFiles.size){'
    'var z=C._modFiles.size(t.modId,t.rel);if("number"==typeof z)return 0<=z}return!!S(e)}' + a)
a = 'k.exists=tg(function(){return sg.exists(this._path)||!!S(this._path)||b(this._path)}),k.isFile=tg(function(){return sg.isFile(this._path)||!!S(this._path)}),'
add('S18-510c2-file-exists-uses-index', 'jvm:js_bridge.js', br, a,
    'k.exists=tg(function(){' + LOG + 'return sg.exists(this._path)||__s18has(this._path)||b(this._path)}),k.isFile=tg(function(){return sg.isFile(this._path)||__s18has(this._path)}),')
os.makedirs(os.path.join(S18, 'recipes'), exist_ok=True)
json.dump(R, open(os.path.join(S18, 'recipes', '510-S18-lookup-fast-paths.json'), 'w', encoding='utf-8'), indent=1)
print(len(R), 'entries')
