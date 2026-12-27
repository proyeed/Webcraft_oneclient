import re,sys,glob
def ana(f):
    L=[]
    for ln in open(f,encoding='utf-8',errors='replace'):
        m=re.match(r'\s*([\d.]+) (\S+) (.*)',ln.rstrip('\n'))
        if m: L.append((float(m.group(1)),m.group(2),m.group(3)))
    nav=[t for t,k,s in L if k=='navigated']
    first={}
    out=[]
    for t,k,s in L:
        if k.startswith('log-') and s.startswith('[worker] '):
            body=s[9:].strip()
            t0=first.get(body)
            if t0 is not None: out.append((t0,t,t-t0,body[:80]))
        else:
            first[s.strip()]=t
    # merge into blocks: group relays arriving at same time
    blocks={}
    for t0,t1,d,b in out:
        k=round(t1,0)
        if k not in blocks or blocks[k][0]>t0: blocks[k]=(t0,t1,b)
    print('##',f.split('handover\\')[-1],'navigated at',nav)
    for k in sorted(blocks):
        t0,t1,b=blocks[k]
        if t1-t0>=1: print('   main thread ran no task from <=%7.1f to %7.1f : %6.1f s   (first held worker line: %s)'%(t0,t1,t1-t0,b))
for f in sys.argv[1:]:
    for g in glob.glob(f): ana(g)

