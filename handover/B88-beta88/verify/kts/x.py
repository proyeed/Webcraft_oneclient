import sys
B=sys.argv[1]
s=open(B+r'\tools\manual_ports.py',encoding='utf-8-sig').read()
k="block = r'''"; a=s.index(k)+len(k); b=s.index("'''",a)
open(B+r'\verify\kts\block.kts','w',encoding='utf-8').write(s[a:b])
