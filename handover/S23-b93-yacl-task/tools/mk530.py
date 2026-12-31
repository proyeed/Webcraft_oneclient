"""S20 recipe 530: three of Webcraft's own JDK-emulation helpers on Fabric's per-probe path chain do less work, same answers.
Target jvm:js_bridge.js (shared by both pages and both realms). Anchors checked x1 against S20\\src\\s19L
(dump of b93-25-lithium + 500 + 510 + 520; none of those recipes touches these texts).

530a  jvmfs isDirectory/isFile/exists: for a /_modjar path the engine kind is asked first and the vault-name test M()
      only when the kind is non-zero. Old: `!M(e) && K===g.kind(e)`; new for /_modjar: `K===g.kind(e) && !M(e)`.
      Both are an AND of the same two values; M is a pure string test; g.kind for /_modjar is answered by the engine's
      own rule (FileExports.clean refuses ModJarFs paths before looking anything up; recipe 520 answers 0 in JS after
      its 64 checked calls). So the boolean is the same, and when kind is 0 (every /_modjar path) M is skipped.
      Other paths keep the old order (M first), so the engine is still never asked about a vault-named path.
530b  java.nio.file.Path.resolve(x): the backslash replace runs only when the text has a backslash (replace of a text
      with no backslash returns an equal string), and the base's '/.' tail test uses two charCode compares instead of
      slice(-2) (same condition: length > 2 and the last two chars are '/' '.').
530c  ae(), the /_modjar/<mod>/<rel> parse: the leading/trailing-slash strip of rel runs only when rel starts or ends
      with '/' (otherwise the regex replace returns an equal string).
Writes S20\\recipes\\530-S20-path-chain.json."""
import json, os
H = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover'
S20 = os.path.join(H, 'S21-b93-startup-profile')
br = open(os.path.join(S20, 'src', 's19L', 'jvm_js_bridge.js'), encoding='utf-8').read()
MJ = 'e.startsWith("/_modjar")&&(8===e.length||47===e.charCodeAt(8))'
a1 = ('isDirectory(e){e=Dr(e);return g?!M(e)&&2===g.kind(e):!!b()[e]},'
      'isFile(e){e=Dr(e);return g?!M(e)&&1===g.kind(e):null!==O(e)},'
      'exists(e){e=Dr(e);return g?!M(e)&&0!==g.kind(e):null!==O(e)||!!b()[e]}')
r1 = ('isDirectory(e){e=Dr(e);return g?(' + MJ + '?2===g.kind(e)&&!M(e):!M(e)&&2===g.kind(e)):!!b()[e]},'
      'isFile(e){e=Dr(e);return g?(' + MJ + '?1===g.kind(e)&&!M(e):!M(e)&&1===g.kind(e)):null!==O(e)},'
      'exists(e){e=Dr(e);return g?(' + MJ + '?0!==g.kind(e)&&!M(e):!M(e)&&0!==g.kind(e)):null!==O(e)||!!b()[e]}')
a2 = ('R.resolve=function(e){var t=!(!e||"object"!=typeof e||void 0===e._path),r=t?String(e._path||""):Zm(e).replace(/\\\\/g,"/");'
      'return r&&"."!==r?t&&e._relative||"/"!==r.charAt(0)?(e=(t=2<(t=this._path||(this._relative?"":"/")).length&&"/."===t.slice(-2)?t.slice(0,-2):t)?t+"/"+r:r,(this._relative?T:L)(e)):L(r):this},')
r2 = ('R.resolve=function(e){var t=!(!e||"object"!=typeof e||void 0===e._path),r=t?String(e._path||""):(r=Zm(e),r.indexOf("\\\\")<0?r:r.replace(/\\\\/g,"/"));'
      'return r&&"."!==r?t&&e._relative||"/"!==r.charAt(0)?(e=(t=2<(t=this._path||(this._relative?"":"/")).length&&46===t.charCodeAt(t.length-1)&&47===t.charCodeAt(t.length-2)?t.slice(0,-2):t)?t+"/"+r:r,(this._relative?T:L)(e)):L(r):this},')
a3 = 'rel:e.replace(/^\\/+|\\/+$/g,"")}:null;"string"==typeof k&&(ae.__k=k'
r3 = 'rel:47===e.charCodeAt(0)||47===e.charCodeAt(e.length-1)?e.replace(/^\\/+|\\/+$/g,""):e}:null;"string"==typeof k&&(ae.__k=k'
once = ('console.info("[S20] path chain: /_modjar exists/isFile/isDirectory ask the engine kind '
        'before the vault-name test, Path.resolve and the /_modjar parse skip no-op replaces");')
# the log line goes into attachEngine (runs once per realm), not into a hot method
a4 = 'attachEngine(e){if(g=e||null){'
r4 = a4 + once
R = []
for i, (a, r, nm, tg) in enumerate([(a1, r1, 'S20-530a-modjar-kind-first', 'jvm:js_bridge.js'),
                                    (a2, r2, 'S20-530b-path-resolve-no-op-replace', 'jvm:js_bridge.js'),
                                    (a3, r3, 'S20-530c-modjar-parse-no-op-strip', 'jvm:js_bridge.js'),
                                    (a4, r4, 'S20-530d-log-line', 'jvm:js_bridge.js')]):
    assert br.count(a) == 1, (nm, br.count(a))
    R.append(dict(id=nm, target=tg, anchor=a, replacement=r))
os.makedirs(os.path.join(S20, 'recipes'), exist_ok=True)
json.dump(R, open(os.path.join(S20, 'recipes', '530-S20-path-chain.json'), 'w', encoding='utf-8'), indent=1)
print('ok x1', [x['id'] for x in R])

