import re,sys
from collections import Counter
def kinds(p):
    out=Counter()
    for l in open(p,encoding='utf-8',errors='replace'):
        if 'NullPointerException' not in l or 'fakeMethod' in l: continue
        l=re.sub(r'^\s*(CONSOLE\s+)?[\d.]*\s*','',l)
        out[re.sub(r'\d+','N',l)[:200]]+=1
    return out
a=kinds(sys.argv[1]); b=kinds(sys.argv[2])
print('A6 kinds',len(a),'E9-k1 kinds',len(b))
for k in b:
    if k not in a: print('NEW:',b[k],k)
