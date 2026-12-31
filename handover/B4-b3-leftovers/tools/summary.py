"""Mod record counts of a run and the records of task B4's mods. Usage: python summary.py <records.json>"""
import sys, json, collections
MINE = ['overflowanimations', 'polytone', 'debugify', 'entity_texture_features', 'cwb', 'ukulib', 'betterscreens',
        'smoothskies', 'quick-pack', 'asynclogger', 'modernfix']
r = json.load(open(sys.argv[1], encoding='utf-8'))
c = collections.Counter(x['status'] for x in r)
print('records', len(r), ' '.join(f'{k}={v}' for k, v in sorted(c.items())), '(B2 B-c3: active=120 partial=17 error=4)')
for x in r:
    if x['id'] in MINE:
        print(' ', x['id'].ljust(24), x['status'].ljust(8), 'errors', x['errors'], (x.get('first') or '')[:160])
