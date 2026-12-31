exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
z=mods["polydium"]["zip"]; c=json.loads(z.read("mixins.polydium.json").decode("utf-8-sig"),strict=False)
print({k:(v if not isinstance(v,list) else (len(v),v[:5])) for k,v in c.items()})
n=[x for x in z.namelist() if "MixinDeferredSky" in x]; print(n)
# which configs have zero parsed classes
bad=0
for mid,rec in mods.items():
    for m in rec["mixins"]:
        cfg=m if isinstance(m,str) else m.get("config")
        try: j=json.loads(rec["zip"].read(cfg).decode("utf-8-sig"),strict=False)
        except Exception as e: print("CFG FAIL",mid,cfg,e); bad+=1
print("bad",bad)
