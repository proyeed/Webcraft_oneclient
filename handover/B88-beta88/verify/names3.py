import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
for m in re.finditer(r'function (\w+)\((\w+),(\w+)\)\{\s*if\(\2\._bgDecoded',s): print(m.group(0))
for m in re.finditer(r'function (\w+)\([^)]*\)\{\n?[^\n]*_bgDecoded',s): print('B',m.group(0)[:150])
i=s.find('function stepBgFiber('); print(s[i-200:i+60])
