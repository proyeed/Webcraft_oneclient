"""S32: apply a recipe JSON to a translator dump (each anchor must match exactly once). usage: apply.py IN RECIPE OUT"""
import sys, json
t = open(sys.argv[1], encoding='utf-8').read()
for e in json.load(open(sys.argv[2], encoding='utf-8')):
    assert t.count(e['anchor']) == 1, (e['id'], t.count(e['anchor']))
    t = t.replace(e['anchor'], e['replacement']); print('ok', e['id'])
open(sys.argv[3], 'w', encoding='utf-8', newline='').write(t)
