"""S19 recipe 520: the translator's fsOps.kind answers /_modjar paths with 0 in JS instead of calling the mod engine's x_fsKind.

Why the answer is exact (Webcraft beta.93 source, target_teavm_263/src/main/java/net/minecraft/client/web/engine/):
  FileExports.x_fsKind(path) is  `key = clean(path); return key == null ? 0 : kind(key);`
  clean() returns null whenever ModJarFs.inside(key) is true, before anything else is looked up, and
  ModJarFs.inside(key) is  `key.startsWith("/_modjar") && (key.length() == 8 || key.charAt(8) == '/')`.
  So for every such string x_fsKind returns 0, whatever the engine's files hold, before or after any write, rename or
  delete. It is a fixed function of the path text, not a stored answer. (ModJarFs's own entries are read-only too:
  createFile throws, writable accessors are null, delete/adopt return false.)
The JS test below is the same test on the same JS string the engine would receive (Ref.inS gives the same UTF-16 text).
Safety net: the first 64 /_modjar calls are still sent to the engine and compared; if the engine ever answers non-zero,
the JS answer is turned off for the rest of the session (warning logged) and every call goes to the engine as before.
Anchor checked x1 against S18\\src\\s17L (b93-25-lithium + S17 recipe 500; 510 does not touch this text).
Writes S19\\recipes\\520-S19-fskind-modjar.json."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S19 = os.path.join(H, 'S19-engine-fskind-modjar')
tr = open(os.path.join(H, 'S18-b93-25-vfs-lookups', 'src', 's17L', 'jvm_js_translator.js'), encoding='utf-8').read()
anchor = 'let ya={kind(e){return j.x_fsKind(e)},read(e){'
assert tr.count(anchor) == 1, tr.count(anchor)
repl = ('let __s19={n:0,off:0,said:0},ya={kind(e){'
        'if(!__s19.off&&"string"==typeof e&&e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))){'
        'if(__s19.n<64){__s19.n++;var z=j.x_fsKind(e);'
        'if(0!==z){__s19.off=1;console.warn("[S19] engine answered "+z+" for "+e+"; the JS answer for /_modjar paths is off")}'
        'return z}'
        '__s19.said||(__s19.said=1,console.info("[S19] x_fsKind: /_modjar paths answered 0 in JS, the engine\'s own rule '
        '(FileExports.clean refuses ModJarFs paths); first 64 checked against the engine"));'
        'return 0}'
        'return j.x_fsKind(e)},read(e){')
R = [dict(id='S19-520-fskind-modjar-zero', target='jvm:js_translator.js', anchor=anchor, replacement=repl)]
json.dump(R, open(os.path.join(S19, 'recipes', '520-S19-fskind-modjar.json'), 'w', encoding='utf-8'), indent=1)
print('ok x1', R[0]['id'])
