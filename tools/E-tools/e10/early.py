import json,re
rows=json.load(open('ctor-mixins.json',encoding='utf-8'))
log=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\E9-k1-console.log',encoding='utf-8',errors='replace').read()
early=set()
for m in re.finditer(r'Mixin accessor interfaces added to \d+ early-defined game class\(es\), \d+ accessor/invoker method\(s\): ([^|\n]*)',log):
    for x in re.findall(r'([A-Za-z$0-9]+)<-',m.group(1)): early.add(x)
print('early simple names', sorted(early))
hit=[r for r in rows if r['engine'] and r['target'].rsplit('/',1)[1] in early]
for r in hit: print(r['kind'],r['target'],r['mixin'].rsplit('/',1)[1],r['handler'],r['methods'],[a.get('target','')[:80] for a in r['at']])
