import json,re,sys
sys.path.insert(0,sys.argv[1]+r'\tools')
r=[x for x in json.load(open(sys.argv[1]+r'\recipes\19__094-A6-renderiteminhand-native-hooks.json',encoding='utf-8'))][0]
s=r['replacement']; print('ANCHOR',r['anchor'])
for nm in ['l','f']:
    for m in list(re.finditer(r'(?<![\w$.])%s(?![\w$])'%nm,s))[:4]: print(nm,'|',s[max(0,m.start()-70):m.end()+40])
import srcport as S
ch=S.chain('jvm:js_translator.js'); R=ch['before']['A6-renderiteminhand-native-hooks']
i=R.find(r['anchor']); print('R around anchor:', R[i-700:i+80])
