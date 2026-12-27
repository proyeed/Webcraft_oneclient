r"""Write S8's recipe (beta.93) into S8-b93-one-reload\recipes.
213 (boot:4): Console evidence for the one-load start. At page open it logs how many resource packs, and how many
     extracted mod packs (file/__mcweb_mod_*), Webcraft's saved options.txt lists (localStorage key mc:/options.txt).
     Each time Minecraft saves options.txt with a different pack list, it logs the new counts. Logging only: the
     value written, and what setItem returns, are unchanged.
"""
import json, os
OUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'recipes')
os.makedirs(OUT, exist_ok=True)
CODE = (
    '(function(){try{var __s8k="mc:/options.txt",__s8last=null;'
    'function __s8packs(v){var m=/(?:^|\\n)resourcePacks:(\\[[^\\n]*\\])/.exec(String(v||""));if(!m)return null;try{var a=JSON.parse(m[1]);return Array.isArray(a)?a:null}catch(e){return null}}'
    'function __s8say(w,v){var a=__s8packs(v),n=a?a.length:0,k=a?a.filter(function(x){return 0===String(x).indexOf("file/__mcweb_mod_")}).length:0,s=n+"/"+k;'
    'if(s===__s8last)return;__s8last=s;console.info("[S8-213] options.txt "+w+": "+(null==v?"not saved yet (first start)":n+" resource pack(s), "+k+" of them extracted mod pack(s)"))}'
    'var __s8cur=window.localStorage.getItem(__s8k);__s8say("at page open",__s8cur);'
    'var __s8set=Storage.prototype.setItem;Storage.prototype.setItem=function(k,v){var r=__s8set.apply(this,arguments);'
    'try{k===__s8k&&this===window.localStorage&&__s8say("saved",v)}catch(e){}return r}}catch(e){}})();'
)
r213 = [{"id": "S8-213-log-options-pack-list", "target": "boot:4",
         "anchor": "function W(e){var t;", "replacement": CODE + "function W(e){var t;"}]
p = os.path.join(OUT, '213-S8-log-saved-pack-list.json')
json.dump(r213, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print('wrote', p)
