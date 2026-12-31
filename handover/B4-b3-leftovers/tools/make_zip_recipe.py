"""Write recipes\\047-b4-zip-engine.json: B3's zip view (entries()/stream()/size()) also for a ZipFile the engine itself
opened (FilePackResources' SharedZipFileAccess runs in the WASM engine, so the object carries no __wcAs/__wcZipArg tag).
Polydium's MixinZipPackIndex and quick-pack hand such an object to interpreted code, which calls zipFile.entries().
Both recipes apply after B3's 030 (they anchor on text b3-zip-view-methods adds)."""
import json
from pathlib import Path
H = Path(__file__).resolve().parent.parent
rec = [
    {
        "id": "b4-zip-engine-receiver",
        "target": "jvm:js_translator.js",
        "note": "an engine ZipFile/JarFile (n.__e, call site owner java/util/zip/ZipFile or java/util/jar/JarFile) gets the same view as a mod-created one",
        "anchor": 'if("object"==typeof n&&void 0!==n.__wcAs){var zv=',
        "replacement": 'if("object"==typeof n&&(void 0!==n.__wcAs||void 0!==n.__e&&("java/util/zip/ZipFile"===a.o||"java/util/jar/JarFile"===a.o||"java/util/zip/ZipFile"===r.name||"java/util/jar/JarFile"===r.name))){var zv=',
    },
    {
        "id": "b4-zip-engine-path",
        "target": "jvm:js_translator.js",
        "note": "archive path of an engine ZipFile: its own getName() (java.util.zip.ZipFile.getName returns the path it was opened on)",
        "anchor": 'else if("function"==typeof z.getName)p=z.getName();',
        "replacement": 'else if("function"==typeof z.getName)p=z.getName();else if(void 0!==z.__e)try{p=t.invokeVirtual(z,"getName","()Ljava/lang/String;",[]),"string"!=typeof p&&null!=p&&(p=String(p))}catch(x){p=null}',
    },
    {
        "id": "b4-zip-engine-entry",
        "target": "jvm:js_translator.js",
        "note": "each listed entry of an engine ZipFile is the engine's own getEntry(name), so FilePackResources' getInputStream(entry) and ZipEntry calls work on it",
        "anchor": 'if("function"==typeof z.getEntry)try{en=z.getEntry(d.name)}catch(x){en=null}',
        "replacement": 'if("function"==typeof z.getEntry)try{en=z.getEntry(d.name)}catch(x){en=null}else if(void 0!==z.__e)try{en=t.invokeVirtual(z,"getEntry","(Ljava/lang/String;)Ljava/util/zip/ZipEntry;",[d.name])}catch(x){en=null}',
    },
]
out = H / 'recipes' / '047-b4-zip-engine.json'
out.write_text(json.dumps(rec, indent=1), encoding='utf-8')
print('wrote', out)
