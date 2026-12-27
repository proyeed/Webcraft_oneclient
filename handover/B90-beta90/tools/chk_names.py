import re,sys,json,glob
N=sys.argv[1]
a=open(N+r'\tools\x88b\jvm\js_translator.js',encoding='utf-8').read(); b=open(N+r'\tools\x90\jvm\js_translator.js',encoding='utf-8').read()
def d(s,n):
    out=[]
    for p in (r'function %s\(.{0,90}'%re.escape(n), r'(?<![\w$.])%s=(?!=).{0,90}'%re.escape(n)):
        out+= [m.group(0) for m in re.finditer(p,s)][:2]
    return out[:3]
want={'b3-zip-view-methods':[('cl','vl'),('xl','Bl')],'A6-renderiteminhand-native-hooks':[('Jo','Yo')],'S5-160-hold-finds-nest-readers':[('$','K')],'W3-java-lang-foreign':[('ps','Os'),('pt','vt'),('rs','hs'),('wr','Cr')]}
for f in glob.glob(N+r'\p1\recipes\*.json'):
    for r in json.load(open(f,encoding='utf-8')):
        for x,y in want.get(r['id'],[]):
            s=r['replacement']; us=[s[max(0,m.start()-50):m.end()+30] for m in re.finditer(r'(?<![\w$.])%s(?![\w$])'%re.escape(x),s)][:2]
            print('==',r['id'],x,'->',y); print('  use:',us); print('  b88',x,d(a,x)[:2]); print('  b90',y,d(b,y)[:2]); print('  b90',x,d(b,x)[:1])
