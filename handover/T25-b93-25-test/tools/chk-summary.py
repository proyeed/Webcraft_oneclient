import re,collections
L=open(r'logs\chk1.console.log',encoding='utf-8',errors='replace').read().splitlines()
def norm(s): return re.sub(r'\d+','#',s)[:220]
err=collections.Counter(); first={}
lo=collections.Counter(); lofirst={}
for ln in L:
    m=re.match(r'\s*([\d.]+) (\S+) (.*)',ln)
    if not m: continue
    t,lv,msg=m.groups()
    if lv in('error','log-error'):
        k=norm(msg); err[k]+=1; first.setdefault(k,t)
    if re.search(r'left out|Pruned|leftout|translation error|partial',msg,re.I) and lv!='log':
        k=norm(msg); lo[k]+=1; lofirst.setdefault(k,t)
with open(r'logs\chk1.errors.txt','w',encoding='utf-8') as f:
    f.write('== error / log-error lines grouped (count, first time s, message with digits as #)\n')
    for k,c in err.most_common(): f.write('%4d %7s %s\n'%(c,first[k],k))
    f.write('\n== left out / pruned / translation error / partial lines grouped\n')
    for k,c in lo.most_common(): f.write('%4d %7s %s\n'%(c,lofirst[k],k))
print(len(err),sum(err.values()),len(lo),sum(lo.values()))
