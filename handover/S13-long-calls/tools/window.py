import re,sys,collections
f,a,b=sys.argv[1],float(sys.argv[2]),float(sys.argv[3])
L=[]
for ln in open(f,encoding='utf-8',errors='replace'):
    m=re.match(r'\s*([\d.]+) (\S+) (.*)',ln.rstrip('\n'))
    if m:
        t=float(m.group(1))
        if a<=t<=b and not m.group(2).startswith('log-'): L.append((t,m.group(3)))
print(len(L),'lines')
prev=a
def key(s):
    m=re.match(r'(\[[^\]]+\](?: \[[^\]]+\])?(?: minecraft - )?)',s); return (m.group(1) if m else s[:30])[:60]
# bins of 3 s: count and top prefixes
B=collections.defaultdict(list)
for t,s in L: B[int((t-a)//3)].append(s)
for k in sorted(B):
    c=collections.Counter(key(s) for s in B[k])
    print('%6.1f-%6.1f %5d  %s'%(a+3*k,a+3*k+3,len(B[k]),'; '.join('%s x%d'%(p,n) for p,n in c.most_common(3))))
print('== gaps >= 1.5 s')
for i in range(1,len(L)):
    if L[i][0]-L[i-1][0]>=1.5: print('%5.1fs  %6.1f %s\n              -> %6.1f %s'%(L[i][0]-L[i-1][0],L[i-1][0],L[i-1][1][:150],L[i][0],L[i][1][:150]))
