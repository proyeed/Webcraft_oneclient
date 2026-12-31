import json,sys,glob
want=set(sys.argv[2:])
for f in sorted(glob.glob(sys.argv[1]+r'\recipes\*.json')):
    for r in json.load(open(f,encoding='utf-8')):
        if r['id'] in want: print('==',r['id']); print(' A:',r['anchor']); print(' R:',r['replacement'][:5000]); print(' binds',r.get('binds'))
