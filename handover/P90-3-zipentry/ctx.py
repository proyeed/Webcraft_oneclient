import re,sys
s=open(sys.argv[1],encoding='utf-8',errors='replace').read()
pat=sys.argv[2]; before=int(sys.argv[3]); after=int(sys.argv[4]); lim=int(sys.argv[5]) if len(sys.argv)>5 else 20
for k,m in enumerate(re.finditer(re.escape(pat),s)):
    if k>=lim: break
    p=m.start(); print('@',p, s[max(0,p-before):p+after].replace('\n',' ')); print('-----')
