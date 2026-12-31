import json,re
rows=json.load(open('ctor-mixins.json',encoding='utf-8'))
log=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\E9-k1-console.log',encoding='utf-8',errors='replace').read()
early=set()
for m in re.finditer(r'Mixin accessor interfaces added to \d+ early-defined game class\(es\), \d+ accessor/invoker method\(s\): ([^|\n]*)',log):
    early|=set(re.findall(r'([A-Za-z$0-9]+)<-',m.group(1)))
seen=set()
for r in rows:
    if not r['engine'] or r['target'].rsplit('/',1)[1] not in early: continue
    k=(r['target'],r['kind'],r['handler'])
    if k in seen: continue
    seen.add(k)
    print('| `%s` | %s | %s `%s` | %s | %s |'%(r['target'].rsplit('/',1)[1],r['kind'],r['mixin'].rsplit('/',1)[1],r['handler'],r['jar'],(r['at'][0].get('target','') if r['at'] else '')[:70]))
print('engine-class ctor injectors total', sum(1 for r in rows if r['engine']), 'targets', len({r['target'] for r in rows if r['engine']}))
wrap={r['target'] for r in rows if r['engine'] and r['kind'] in ('WrapOperation','Redirect','ModifyArg','ModifyArgs','ModifyExpressionValue','ModifyVariable','ModifyConstant','WrapWithCondition')}
print('engine targets with call-site/value ctor injectors:', len(wrap))
