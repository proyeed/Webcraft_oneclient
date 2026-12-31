"""Debug-only trace inside hook H1's interface pass. Not part of the hand-over."""
from pathlib import Path
p = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\patched-js\js_translator.js')
s = p.read_text(encoding='utf-8')
a = 'for(const __tt of __t){let __r=y.resolveClassName(__tt);'
assert s.count(a) == 1
s = s.replace(a, a + 'if(String(__r).indexOf("client/renderer/GameRenderer")>=0)console.log("[mods] cce-trace pass "+__own+" -> "+__r+" defined="+y.definedClasses.has(__r)+" native="+y.nativeClasses.has(__r)+" ifs="+JSON.stringify(__if));', 1)
b = 'try{for(const[__mn,__p]of T){'
assert s.count(b) == 1
s = s.replace(b, 'console.log("[mods] cce-trace pass start size="+(T&&T.size));' + b, 1)
p.write_text(s, encoding='utf-8')
print('pass trace inserted')
