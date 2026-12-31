import re,sys
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
pat=sys.argv[2]; w=int(sys.argv[3]) if len(sys.argv)>3 else 200; mx=int(sys.argv[4]) if len(sys.argv)>4 else 40
n=0
for m in re.finditer(pat,s):
    print(m.start(), repr(s[max(0,m.start()-w):m.start()+w])); print('--'); n+=1
    if n>=mx: break
