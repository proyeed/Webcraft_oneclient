import re,sys
s=open(sys.argv[1],encoding='utf-8').read()
for n in ['Ft']:
    for pat in [r'function %s\(' % n, r'(?<![\w$.])%s=function\(' % n, r'(?<![\w$.])%s=\(' % n]:
        for m in list(re.finditer(pat,s))[:3]: print(n,'|',s[m.start():m.start()+400])
    for m in list(re.finditer(r'(?<![\w$.])Ft\(',s))[:4]: print('use|',s[m.start()-80:m.start()+80])
