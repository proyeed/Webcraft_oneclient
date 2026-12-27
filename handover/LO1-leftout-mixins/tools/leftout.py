import re, sys
T=sys.argv[1] if len(sys.argv)>1 else 'chk1'
L=open(r'logs\%s.console.log'%T,encoding='utf-8',errors='replace').read().splitlines()
lo=set();pr=set();te=set()
for ln in L:
    m=re.search(r'\[mod-loader\] Mixin (\S+) does not fit (\S+) and is left out: (\w+)',ln)
    if m: lo.add('%s -> %s (%s)'%m.groups())
    m=re.search(r'Pruned (\d+) incompatible \S+ injector\(s\) from compat mixin (\S+): (.*)',ln)
    if m: pr.add('%s: %s (%s)'%(m.group(2),m.group(3)[:160],m.group(1)))
    if re.search(r'translation error',ln,re.I): te.add(re.sub(r'^\s*[\d.]+ ','',ln)[:260])
with open(r'logs\%s.leftout.txt'%T,'w',encoding='utf-8') as f:
    f.write('== left out (%d distinct)\n'%len(lo)); f.writelines(x+'\n' for x in sorted(lo))
    f.write('\n== pruned injectors (%d distinct mixins)\n'%len(pr)); f.writelines(x+'\n' for x in sorted(pr))
    f.write('\n== translation error lines (%d distinct)\n'%len(te)); f.writelines(x+'\n' for x in sorted(te))

