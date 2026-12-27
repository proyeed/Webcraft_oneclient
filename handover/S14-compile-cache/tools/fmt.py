import sys,re
t=open(r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B93-13\x13L\jvm\js_translator.js",encoding="utf-8").read()
a,b=int(sys.argv[1]),int(sys.argv[2])
s=t[a:b]
out=[];depth=0;line=[];i=0;q=None;esc=False
for ch in s:
    line.append(ch)
    if esc: esc=False;continue
    if ch=='\\': esc=True;continue
    if q:
        if ch==q: q=None
        continue
    if ch in "\"'`": q=ch;continue
    if ch=='{': depth+=1
    if ch=='}': depth-=1
    if ch in ';{}':
        out.append("  "*max(0,min(depth,40))+"".join(line).strip()); line=[]
out.append("".join(line))
open(sys.argv[3],"w",encoding="utf-8").write("\n".join(out))

