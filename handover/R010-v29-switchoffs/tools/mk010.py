r"""R010: write the replacement recipe-010 filter.
Reads LO1\recipes5\01__010-v29-hooks-C.json (read only) and writes
  recipe\01__010-v29-hooks-C.R010.json      = whole 010 with tr-mixin-config-filter replaced (drop-in for the builder)
  recipe\010-R010-mixin-config-filter.entry.json = only the replaced entry
  recipes-test\01__010-v29-hooks-C.json     = same as the first, for R010's own test build
The new filter keeps v29's BOM-tolerant JSON read (At) and drops no mixin, plugin or list."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SRC = R.parent / 'LO1-leftout-mixins' / 'recipes5' / '01__010-v29-hooks-C.json'
NEW = ('((s,a,o)=>{try{let e=At(Hc(a)),i=String(e.package||"").replace(/\\./g,"/"),l=!1;'
       'let t=function(t){if(!Pu(t))return t;var a=[];for(let e=0;e<t.length;e++){var n=t[e];var r=(')
d = json.loads(SRC.read_text(encoding='utf-8'))
hit = [r for r in d if r.get('id') == 'tr-mixin-config-filter']
assert len(hit) == 1
r = hit[0]
r['replacement'] = NEW
r.pop('binds', None); r['binds'] = {"At": "function At(e){if(!e)return null;let i=String(e);65279===i.charCodeAt(0)"}
r['_note_R010'] = ('R010 2026-12-27: v29 BOM-tolerant parse (At) kept; no mixin dropped. Ixeris ixeris.mixins.json (all 11) '
                   'and ixeris.core.mixins.json (plugin + getMixins kept), RSLS access.ISoundExecutor / MixinSoundExecutor, '
                   'ImmediatelyFast font_atlas_resizing.MixinFontTexture all reach Mixin.')
(R / 'recipe').mkdir(exist_ok=True)
(R / 'recipe' / '010-R010-mixin-config-filter.entry.json').write_text(json.dumps([r], indent=1, ensure_ascii=False), encoding='utf-8')
txt = json.dumps(d, indent=1, ensure_ascii=False)
(R / 'recipe' / '01__010-v29-hooks-C.R010.json').write_text(txt, encoding='utf-8')
(R / 'recipes-test' / '01__010-v29-hooks-C.json').write_text(txt, encoding='utf-8')
print('ok', len(d), 'entries')
