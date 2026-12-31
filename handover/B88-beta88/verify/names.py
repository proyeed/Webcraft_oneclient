import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
for pat in [r'(\w+)=\{__bgYield:(?:true|!0)\}', r'(\w+)\(\w+\.code,\w+\.cp\)\.insns', r'(\w+)\([^()]*?\.code,[^()]*?\)\.insns', r'function stepBgFiber\(']:
    ms=list(re.finditer(pat,s)); print(pat, len(ms), sorted(set(m.group(1) if m.groups() else m.group(0) for m in ms))[:8])
