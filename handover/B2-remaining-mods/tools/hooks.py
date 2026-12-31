"""Task B2 hook edits on Webcraft beta.54's js_translator (applied after port.py writes the translator).
Each hook is (name, anchor, replacement); the anchor must occur exactly once.
Usage: python hooks.py [--trace]   (rewrites WB/patched-js/js_translator.js in place)"""
import sys, json
from pathlib import Path
P = Path(r'C:\Users\JJ\Documents\Codex\2026-12-08\con\work\webcraft-B\patched-js\js_translator.js')
OUT = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B2-remaining-mods\hooks.json')

# H1: mixin-added interfaces on game classes that were defined before the mixins were armed.
# The engine defines engine-backed classes (GameRenderer, ...) early; later mixin passes only patch their methods,
# so an accessor interface (or a class mixin's own interfaces) never reaches the class and a cast such as
# (GameRendererAccessor) Minecraft.getInstance().gameRenderer throws ClassCastException. Webcraft already does this
# for Fabric API accessor-only configs; H1 does the same for every mixin class whose @Mixin target is already defined.
H1_ANCHOR = 'for(let e=0;e<M.length;e++){var o=M[e];if(o&&o.fabricAccessorOnly){'
H1_CODE = ('try{for(const[__mn,__p]of T){if(!__p||!cu(__p.annotations))continue;let __t=[];for(const __a of __p.annotations){'
           'if(__a&&"org/spongepowered/asm/mixin/Mixin"===__a.internalName&&__a.values){let __v=__a.values.value,__vs=cu(__v)?__v:__v?[__v]:[];'
           'for(let __x of __vs){__x=__x&&"object"==typeof __x&&__x.className?String(__x.className):"string"==typeof __x?__x.replace(/\\./g,"/"):"";'
           '__x&&__t.push(76===__x.charCodeAt(0)&&__x.endsWith(";")?__x.slice(1,-1):__x)}let __g=__a.values.targets,__gs=cu(__g)?__g:"string"==typeof __g?[__g]:[];'
           'for(let __x of __gs){__x=String(__x||"").replace(/\\./g,"/");__x&&__t.push(__x)}}}if(!__t.length)continue;'
           'let __own=String(__p.name||__mn||"").replace(/\\./g,"/"),__if=0!=(512&(__p.accessFlags|0))?[__own]:cu(__p.interfaces)?__p.interfaces.slice():[];'
           'for(const __tt of __t){let __r=y.resolveClassName(__tt);if((y.nativeClasses.has(__r)||y.definedClasses.has(__r))&&!Uc(__r,y))'
           'for(const __i of __if)__i&&y.addInterface(__r,String(__i),A)}}}catch(__x){"undefined"!=typeof console&&console.warn&&console.warn("[mods] mixin interface pass failed: "+__x)}')
HOOKS = [('H1-mixin-interfaces-on-defined-classes', H1_ANCHOR, H1_CODE + H1_ANCHOR)]

def apply(s):
    for name, a, r in HOOKS:
        assert s.count(a) == 1, (name, s.count(a))
        s = s.replace(a, r, 1)
    return s

if __name__ == '__main__':
    s = P.read_text(encoding='utf-8')
    s = apply(s)
    P.write_text(s, encoding='utf-8')
    OUT.write_text(json.dumps([{'name': n, 'file': 'js_translator.js (p-jvm js_all member)', 'anchor': a, 'replacement': r} for n, a, r in HOOKS], indent=1), encoding='utf-8')
    print('hooks applied', [h[0] for h in HOOKS])
