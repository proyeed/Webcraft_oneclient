import re,sys
src=open(sys.argv[1],encoding='utf-8').read(); mine=open(sys.argv[2],encoding='utf-8').read()
pat=re.compile(r"            elif kind == 'bg':.*?(?=            elif kind == 'shotq')", re.S)
new=pat.search(src).group(0); assert pat.search(mine)
mine=pat.sub(lambda m:new, mine, count=1)
open(sys.argv[2],'w',encoding='utf-8').write(mine); print('bg block replaced', len(new))
