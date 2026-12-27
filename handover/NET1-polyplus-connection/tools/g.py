import sys,re
f=sys.argv[1]; pat=sys.argv[2]; ctx=int(sys.argv[3]) if len(sys.argv)>3 else 200; mx=int(sys.argv[4]) if len(sys.argv)>4 else 5
t=open(f,encoding='utf-8',errors='replace').read()
ms=list(re.finditer(pat,t)); print(f, repr(pat), len(ms))
for m in ms[:mx]:
    print('@%d: %s\n' % (m.start(), t[max(0,m.start()-ctx):m.end()+ctx]))
