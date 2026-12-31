import re,glob,collections,os
pat=re.compile(r"Mixins into (\S+) fit Mojang's bodies, not the port's, for (.*?)(?:\"|\s*$)")
seen=collections.OrderedDict()
for f in sorted(glob.glob(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\T29-b93-29-test\logs\*.log')):
    for line in open(f,encoding='utf-8',errors='replace'):
        m=pat.search(line)
        if m:
            k=(m.group(1),m.group(2).strip())
            seen.setdefault(k,set()).add(os.path.basename(f)+(' worker' if '[worker]' in line else ''))
for (c,ms),fs in seen.items():
    print(c); print('   ',ms); print('   ',sorted(fs))
