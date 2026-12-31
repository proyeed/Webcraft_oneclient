import json, re, sys
h = json.load(open(sys.argv[1], encoding='utf-8'))
s = h[6]['new']
i = s.rfind('name:"Entity Texture Features')
j = s.find('}', i)
print(s[i:i + 6000])
# entry key styles
print('quoted entries', s.count('"original":'), 'unquoted', s.count('original:'))
