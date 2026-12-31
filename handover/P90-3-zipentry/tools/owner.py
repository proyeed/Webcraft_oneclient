import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
p=s.index('_wcZipView(n,sig){')
for pat in ['Object.assign(','.prototype,{','class ']:
    q=s.rfind(pat,0,p); print(pat,q,p-q,s[q:q+120].replace('\n',' '))
m=re.search(r'[,{}]_hasStubAncestor\(',s); print('hasStubAncestor def',m.start() if m else None)
m=re.search(r'[,{}]_inflateGzip\(',s); print('_inflateGzip def',m.start() if m else None)
m=re.search(r'[,{}]makeException\(',s); print('makeException def',m.start() if m else None)
