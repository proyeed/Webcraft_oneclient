r"""R010: recipe 060 (A2 native NBT, owned by A2/the builder) anchors on v29's RSLS rule inside recipe 010's filter.
R010's filter has no RSLS rule, so 060 is re-anchored on the loop's own 'var n=t[e];var r=(' with the same rules.
Writes recipe\10__060-A2-native-nbt-alloc-mixins.R010-anchor.json and the recipes-test copy."""
import json
from pathlib import Path
R = Path(__file__).resolve().parent.parent
SRC = R.parent / 'LO1-leftout-mixins' / 'recipes5' / '10__060-A2-native-nbt-alloc-mixins.json'
d = json.loads(SRC.read_text(encoding='utf-8'))
o = d[0]
TAIL = 'if(s==="rsls.mixins.json"&&i==="com/ishland/fabric/rsls/mixin"&&'
assert o['anchor'] == TAIL and o['replacement'].endswith(TAIL)
o['anchor'] = 'var n=t[e];var r=('
o['replacement'] = 'var n=t[e];' + o['replacement'][:-len(TAIL)] + 'var r=('
o['_note_R010'] = 'R010: same rules as A2 060; anchor moved off v29 RSLS rule, which R010 010 filter no longer has.'
txt = json.dumps(d, indent=1, ensure_ascii=False)
(R / 'recipe' / '10__060-A2-native-nbt-alloc-mixins.R010-anchor.json').write_text(txt, encoding='utf-8')
(R / 'recipes-test' / '10__060-A2-native-nbt-alloc-mixins.json').write_text(txt, encoding='utf-8')
print('ok')
