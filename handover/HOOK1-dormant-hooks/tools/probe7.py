exec(open("scan.py",encoding="utf-8-sig").read().split("rows = []")[0])
for h in hits.get(("client","net/minecraft/client/renderer/LevelRenderer"),[]):
    if h["mod"] in ("polydium","debugify"): print(h["mod"],h["mixin"].split("/")[-1],h["handler"],h["sel"])
for e in json.load(open(OUT+"/source-ports-b32L.json")):
    if "DeferredSky" in e["name"] or "OcclusionDepthCapture" in e["name"]:
        cf=CF(base64.b64decode(e["ported"])); print("PORT",cf.name)
        for md in cf.methods:
            for t,v in cf.annotations(md["attrs"]):
                if "injection" in t or "mixinextras" in t: print("  ",md["name"],t.split("/")[-1],json.dumps(v,default=str)[:300])
print("polydium cfgs", mods["polydium"]["mixins"])
