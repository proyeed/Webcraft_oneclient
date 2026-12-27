import json, glob, os, sys
LOC = {'b3-zip-view-methods': ['cl','xl'], 'S5-160-hold-finds-nest-readers': ['$'], 'W3-java-lang-foreign': ['ps','pt','rs','wr'],
       'E-accessor-ifaces-early-classes': ['ks','ol','sc'], 'b3-zip-tag-engine-alloc': ['N'], 'S3-bg-fair-least-used-first': ['d'],
       'S2-050-moddata-persist-init': ['ks'], 'E-guirenderer-port-range-through-mixins': ['P']}
for f in glob.glob(os.path.join(sys.argv[1], '*.json')):
    d = json.load(open(f, encoding='utf-8')); ch = False
    for r in d:
        for x in LOC.get(r['id'], []):
            if x in (r.get('binds') or {}): del r['binds'][x]; ch = True; print('unbound', r['id'], x)
        if 'binds' in r and not r['binds']: del r['binds']
        if r['id'] == 'A6-renderiteminhand-native-hooks': print('A6 binds', r.get('binds'))
    if ch: json.dump(d, open(f, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
