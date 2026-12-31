import json, re, sys
h = json.load(open(sys.argv[1], encoding='utf-8'))
s = h[6]['new']; print(len(s))
t = re.sub(r'"[^"]{120,}"', '"<STR>"', s)
t = re.sub(r'"[^"\n]{0,200}":"[^"\n]{0,200}",?', '', t)
t = re.sub(r'\{original:"<STR>",ported:"<STR>",length:\d+,name:"[^"]*"\},?', '', t)
print(len(t)); print(t[:8000])
