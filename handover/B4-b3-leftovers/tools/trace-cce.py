"""Debug-only: add a console trace to isInstanceOf for OverflowAnimations' GameRendererAccessor cast.
Writes WB/patched-js/js_translator.js from the current one. Not part of the hand-over."""
from pathlib import Path
p = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\patched-js\js_translator.js')
s = p.read_text(encoding='utf-8')
a = 'isInstanceOf(t,e){if(null==t)return!1;var a=this.resolveClassName(e);'
assert s.count(a) == 1
b = a + ('if(String(a).indexOf("overflowanimations/mixins/accessor/GameRendererAccessor")>=0){try{var __n=this._getClassName(t),__h=this._resolveClassNoInit(__n);'
         'console.log("[mods] cce-trace obj="+__n+" e="+(void 0!==t.__e)+" def.native="+(__h&&__h.isNative)+" eng="+(__h&&void 0!==__h._engSample)+" ifaces="+JSON.stringify(__h&&__h.interfaces)+" super="+(__h&&__h.superName)+" ifaceDef="+!!this._resolveClassNoInit(a))}catch(__x){console.log("[mods] cce-trace err "+__x)}}')
s = s.replace(a, b, 1)
a2 = 'addInterface(e,t,a){if(!e||!t)return!1;'
assert s.count(a2) == 1
s = s.replace(a2, a2 + 'if(String(e).indexOf("GameRenderer")>=0)console.log("[mods] cce-trace addInterface "+e+" <- "+t);', 1)
p.write_text(s, encoding='utf-8')
print('trace inserted')
