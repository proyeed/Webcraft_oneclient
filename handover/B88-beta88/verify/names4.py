import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
i=s.find('acquire:_semAcq')
for m in re.finditer(r'(?:const|function)\s+regNew\b.{0,200}',s): print(m.start(), m.group(0)[:220])
# nearest enclosing function header with rt-ish param before i
j=s.rfind('function install',0,i); print(j, s[j:j+200])
for m in re.finditer(r'\bif\((\w+)\.nativeClasses\.has\(',s[:i]): last=m
print('last nativeClasses.has before:', last.group(1), s[last.start()-120:last.start()+60])
