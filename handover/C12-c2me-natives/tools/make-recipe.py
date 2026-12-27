"""C12: new version of W3's java.lang.foreign recipe (as shipped in b90-6 / B8-b93: recipes\\40__U1-090-W3-java-lang-foreign.json,
byte-identical to W3's recipes\\w3-java-lang-foreign.json). Same three entries, same anchors, same w3-ffm.js; the only
change is the embedded wasm: W3's c2me-opts-natives-math.wasm is replaced by C12's c2me-opts-natives-math-263.wasm
(every W3 / C2ME export kept, plus the three 26.3 kernels). Checks that the old wasm occurs exactly once in the recipe
Anchor 1 only exists after the earlier recipes have run (it is not in stock js_translator.js), so the anchors are\nchecked by tools\\dryrun.py (reapply.py --dry-run over the full b90-6 / B8-b93 recipe sets with this file in place of\nthe old one)."""
import base64, json, hashlib
from pathlib import Path
H = Path(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover')
SRC = H / 'B8-b93' / 'recipes' / '40__U1-090-W3-java-lang-foreign.json'
OLD = H / 'W3-c2me-worlds' / 'natives' / 'wasm' / 'c2me-opts-natives-math.wasm'
NEW = H / 'C12-c2me-natives' / 'natives' / 'wasm' / 'c2me-opts-natives-math-263.wasm'
OUT = H / 'C12-c2me-natives' / 'recipes' / '40__U1-091-C12-W3-java-lang-foreign-263.json'
TR = {'beta.90': H / 'B90-beta90' / 'tools' / 'x90' / 'jvm' / 'js_translator.js', 'beta.93': H / 'B8-b93' / 'x93' / 'jvm' / 'js_translator.js'}
recipe = json.loads(SRC.read_text(encoding='utf-8'))
old64 = base64.b64encode(OLD.read_bytes()).decode()
new64 = base64.b64encode(NEW.read_bytes()).decode()
assert sum(e['replacement'].count(old64) for e in recipe) == 1, 'old wasm not found exactly once'
for e in recipe:
    e['replacement'] = e['replacement'].replace(old64, new64)
recipe[0]['id'] = 'W3-java-lang-foreign'  # same ids: this file replaces the old one, never sits beside it
recipe[0]['_note'] += ' C12 version: the wasm is natives\\wasm\\c2me-opts-natives-math-263.wasm (C12-c2me-natives), which adds the 26.3 float noise kernels c2me_natives_noise_stack_263_get, c2me_natives_noise_stack_263_add_to_volume and c2me_natives_end_islands_263_sample.'
OUT.write_text(json.dumps(recipe, indent=1), encoding='utf-8')
print('wrote', OUT, OUT.stat().st_size, 'bytes sha256', hashlib.sha256(OUT.read_bytes()).hexdigest(), 'wasm', len(NEW.read_bytes()), 'bytes sha256', hashlib.sha256(NEW.read_bytes()).hexdigest())
