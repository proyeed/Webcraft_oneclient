exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
for mid,rec in mods.items():
    fm=jload(rec["zip"].read("fabric.mod.json"))
    cu=fm.get("custom",{}) or {}
    for k,v in cu.items():
        if "lithium" in k or "modernfix" in k or "servercore" in k: print(mid,k,v)
z=mods["lithium"]["zip"]; c=jload(z.read("lithium.mixins.json")); print({k:v for k,v in c.items() if not isinstance(v,list)})
print([n for n in z.namelist() if n.endswith(".properties") or "config" in n.lower()][:20])
