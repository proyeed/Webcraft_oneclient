"""unbind.py: remove the binds rebind.py proposed for names that are locals the replacement declares itself in a comma list
(checked by hand; renaming them would be harmless at best and could shadow an outer name)."""
import json, glob, os
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
LOCALS = {'E-accessor-ifaces-early-classes': ['ks', 'ol', 'sc'],   # ks=Object.keys(..), ol=__isOld(..), sc=webcraftLegacyScancode(v)
          'b3-zip-tag-engine-alloc': ['N'],                       # let f=e,N=i.name
          'S3-bg-fair-least-used-first': ['d'],                   # ...,w=fn(),d=0
          'S2-050-moddata-persist-init': ['ks']}                  # ks=os.getAllKeys(r)
for f in sorted(glob.glob(os.path.join(B, 'recipes', '*.json'))):
    d = json.load(open(f, encoding='utf-8')); ch = False
    for r in d:
        for x in LOCALS.get(r['id'], []):
            if x in (r.get('binds') or {}): del r['binds'][x]; ch = True; print('unbound', r['id'], x)
        if 'binds' in r and not r['binds']: del r['binds']
    if ch: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
