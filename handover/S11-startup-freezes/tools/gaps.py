import re,sys
f=sys.argv[1]
L=[]
for ln in open(f,encoding='utf-8',errors='replace'):
    m=re.match(r'\s*([\d.]+) (\S+) (.*)',ln)
    if m: L.append((float(m.group(1)),m.group(3)[:150]))
print(f, len(L),'lines, last t',L[-1][0])
g=[(L[i+1][0]-L[i][0],i) for i in range(len(L)-1)]
g.sort(reverse=True)
print('== top 25 gaps between consecutive lines')
for d,i in g[:25]:
    print('%6.1fs at %7.1f  BEFORE: %s\n%23s AFTER: %s'%(d,L[i][0],L[i][1],'',L[i+1][1]))
fr=[(t,s) for t,s in L if '[26.3-web] frame' in s]
print('== frame lines',len(fr))
for a,b in zip(fr,fr[1:]):
    if b[0]-a[0]>3: print('frame gap %6.1fs %7.1f->%7.1f  %s'%(b[0]-a[0],a[0],b[0],b[1][:90]))
