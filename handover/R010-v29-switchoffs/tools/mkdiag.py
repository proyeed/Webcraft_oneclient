r"""DIAGNOSTIC ONLY (bisect, never shipped): mkdiag.py OUTDIR MOD_CONFIG MIXIN [MOD_CONFIG MIXIN ...]
Copies recipes-test to OUTDIR and makes R010's 010 filter hold out the named mixins, with a [R010-DIAG] Console line."""
import sys, json, shutil
from pathlib import Path
R = Path(__file__).resolve().parent.parent
out = Path(sys.argv[1]); out.mkdir(exist_ok=True)
for f in (R / 'recipes-test').glob('*.json'): shutil.copy(f, out / f.name)
p = out / '01__010-v29-hooks-C.json'
d = json.loads(p.read_text(encoding='utf-8'))
r = [x for x in d if x['id'] == 'tr-mixin-config-filter'][0]
TAIL = 'var n=t[e];var r=('
assert r['replacement'].endswith(TAIL)
rules = ''
a = sys.argv[2:]
for cfg, mx in zip(a[0::2], a[1::2]):
    rules += ('if(s===%s&&n===%s){l=!0;console.info("[R010-DIAG] diag build holds out "+n);continue}'
              % (json.dumps(cfg), json.dumps(mx)))
r['replacement'] = r['replacement'][:-len(TAIL)] + 'var n=t[e];' + rules + TAIL  # TAIL kept whole: 060 anchors on it
p.write_text(json.dumps(d, indent=1, ensure_ascii=False), encoding='utf-8')
print(r['replacement'][-400:])
