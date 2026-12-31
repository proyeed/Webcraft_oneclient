exec(open("scan.py",encoding="utf-8-sig").read().split("rows = []")[0])
pred=json.load(open(OUT+"/predicted.json"))
for side in ("client","server"):
  for r in pred:
    if r["side"]!=side or not r["dormant"]: continue
    cls,meth=r["key"].split(".",1); name=meth[:meth.index("(")]
    for h in hits.get((side,cls),[]):
        for s in h["sel"]:
            s2=s[s.index(";")+1:] if s.startswith("L") and ";" in s else s
            n=s2.split("(")[0]
            if (n==name or "*" in s2) and h["mod"] not in r["allowed"]:
                print(side, name, "|", h["mod"], h["type"], h["mixin"].split("/")[-1], h["handler"], "|", s)
