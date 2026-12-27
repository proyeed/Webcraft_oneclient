"""List files under a path prefix from a saved GitHub git/trees API response. usage: c2tree.py <saved.txt> <prefix>"""
import json, sys
s = open(sys.argv[1], encoding='utf-8').read()
d = json.loads(s[s.index('{"sha"'):s.rindex('}') + 1])
for t in d['tree']:
    if t['path'].startswith(sys.argv[2]) and t['type'] == 'blob': print(t['path'], t.get('size'))
