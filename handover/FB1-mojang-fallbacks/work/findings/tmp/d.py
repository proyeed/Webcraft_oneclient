import difflib,re,sys
def norm(p):
    out=[]
    for l in open(p,encoding='utf-16',errors='replace'):
        l=l.rstrip()
        if re.match(r'\s+LINENUMBER',l) or re.match(r'\s+FRAME',l): continue
        l=re.sub(r'\bL\d+\b','L',l)
        out.append(l)
    return out
a=norm('sc-mojang-compile.txt'); b=norm('sc-port-web263Compile.txt')
for l in difflib.unified_diff(a,b,'mojang compile','port web263Compile',n=2,lineterm=''): print(l)
