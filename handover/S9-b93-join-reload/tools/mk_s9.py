r"""Write S9's recipe (beta.93) into S9-b93-join-reload\recipes.
214 (boot:4): when Minecraft saves options.txt (localStorage mc:/options.txt) with a resourcePacks list that is not
     the same as the last one seen (page open or last save), it logs what changed: packs added, packs removed, and
     whether only the order changed. Webcraft's Options.updateResourcePacks saves exactly when it decides to reload
     (packsChanged), so a reload after closing the Resource Packs screen shows here with its reason.
     Logging only: setItem's value and return are unchanged. Sorts after S8's 213 (same anchor, its own IIFE).
"""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'recipes')
os.makedirs(OUT, exist_ok=True)
CODE = (
    '(function(){try{var __s9k="mc:/options.txt";'
    'function __s9list(v){var m=/(?:^|\\n)resourcePacks:(\\[[^\\n]*\\])/.exec(String(v||""));if(!m)return null;try{var a=JSON.parse(m[1]);return Array.isArray(a)?a.map(String):null}catch(e){return null}}'
    'var __s9last=__s9list(window.localStorage.getItem(__s9k));'
    'var __s9set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){var r=__s9set.apply(this,arguments);'
    'try{if(k===__s9k&&this===window.localStorage){var n=__s9list(v);if(n&&(!__s9last||n.join("\\n")!==__s9last.join("\\n"))){'
    'var o=__s9last||[],add=n.filter(function(x){return o.indexOf(x)<0}),rem=o.filter(function(x){return n.indexOf(x)<0});'
    'console.info("[S9-214] options.txt resourcePacks changed ("+o.length+" -> "+n.length+"): added "+JSON.stringify(add)+", removed "+JSON.stringify(rem)+(add.length||rem.length?"":", same packs in a new order: "+JSON.stringify(n)));'
    '__s9last=n}}}catch(e){}return r}}catch(e){}})();'
)
r214 = [{"id": "S9-214-log-pack-list-changes", "target": "boot:4",
         "anchor": "function W(e){var t;", "replacement": CODE + "function W(e){var t;"}]
p = os.path.join(OUT, '214-S9-log-pack-list-changes.json')
json.dump(r214, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', p)
