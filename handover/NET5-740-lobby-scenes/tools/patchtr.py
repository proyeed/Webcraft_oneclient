# apply 740b's entry-a change to a translator that already has NET4's 740 (offline test copy)
import json, sys
R = json.load(open(sys.argv[1], encoding='utf-8')); old = json.load(open(sys.argv[2], encoding='utf-8'))
s = open(sys.argv[3], encoding='utf-8').read()
oa = [x for x in old if x['id'] == 'NET4-740-a-helper'][0]['replacement']; na = [x for x in R if x['id'] == 'NET4-740-a-helper'][0]['replacement']
assert s.count(oa) == 1, s.count(oa)
open(sys.argv[4], 'w', encoding='utf-8').write(s.replace(oa, na)); print('ok', sys.argv[4])
