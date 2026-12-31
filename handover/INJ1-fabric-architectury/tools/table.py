import json
d=json.load(open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\engine-table.json',encoding='utf-8'))
print(type(d), list(d.keys())[:20] if isinstance(d,dict) else len(d))
for k,v in d.items():
    print(k, type(v), (len(v) if hasattr(v,'__len__') else v))
s=json.dumps(d)
for k in ['ServerSelectionList$OnlineServerEntry','server/level/ServerPlayerGameMode"']:
    i=s.find(k); print(k, i, s[max(0,i-300):i+500] if i>=0 else '')
