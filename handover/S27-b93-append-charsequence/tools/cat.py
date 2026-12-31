import sys, collections
a=open(sys.argv[1],encoding='utf-8').read().split('\n'); b=open(sys.argv[2],encoding='utf-8').read().split('\n')
c=collections.OrderedDict()
for x,y in zip(a,b):
    if x!=y:
        op,inp,_=x.split(' | ',2); c.setdefault(op,[]).append(inp)
for k,v in c.items(): print(f'{len(v):3} {k}: {",".join(v)}')
print('total', sum(len(v) for v in c.values()))
