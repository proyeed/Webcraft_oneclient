import sys
a=open(sys.argv[1],encoding='utf-8').read().split('\n'); b=open(sys.argv[2],encoding='utf-8').read().split('\n')
n=0
for i in range(max(len(a),len(b))):
    x=a[i] if i<len(a) else '<none>'; y=b[i] if i<len(b) else '<none>'
    if x!=y:
        n+=1
        if n<=int(sys.argv[3] if len(sys.argv)>3 else 400): print('PC :',x); print('WC :',y)
print('differences',n,'of',len(a)-1,'lines')
