import json
pred=json.load(open("../out/predicted.json"))
mt=open(r"C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\scripts\mod_engine\mixins.txt").read().splitlines()
ent=set()
for l in mt:
    p=l.split()
    if len(p)>=3 and p[0]=="mixin": ent.add((p[1],p[2]))
for r in pred:
    if not r["dormant"]: continue
    c,m=r["key"].split(".",1); n=m[:m.index("(")]
    inm = (c,m) in ent or (c,n) in ent
    print(r["side"][:1], "mixins.txt" if inm else "-----", r["key"][:140])
