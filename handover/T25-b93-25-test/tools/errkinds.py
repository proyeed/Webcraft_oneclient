import re,sys,collections
def kinds(p):
    c=collections.Counter()
    for l in open(p,encoding='utf-8',errors='replace'):
        m=re.match(r'\s*([\d.]+) (error|warning|assert) (.*)',l)
        if not m: continue
        t=m.group(3); t=re.sub(r'\d+','N',t)[:110]; c[t]+=1
    return c
a=kinds(sys.argv[1]); b=kinds(sys.argv[2])
print('total',sum(a.values()),'vs',sum(b.values()))
for k,v in a.most_common(25): print(v, b.get(k,0), k)
print('--- new kinds (not in old):')
for k,v in a.most_common():
    if k not in b: print(v,k)
