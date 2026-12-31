"""rec.py <substring-of-id> : print matching recipes from D's 010 recipe file (my copy)"""
import json, sys
P = '\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\010-v29-hooks.json'
for e in json.load(open(P, encoding='utf-8')):
    if any(k in e['id'] for k in sys.argv[1:]):
        print(e['id'], len(e['replacement']))
        print('  A:', e.get('anchor', e.get('regex', ''))[:300])
        print('  R:', e['replacement'][:2500])
        print()
