exec(open("scan.py").read().split("rows = []")[0])
import json
pred=json.load(open(OUT+"/predicted.json"))
for side in ("client","server"):
    for c in ["net/minecraft/client/resources/model/cuboid/CuboidModel"]:
        for h in hits.get((side,c),[]): print("CUBOID",side,h["mod"],h["mixin"],h["handler"],h["sel"])
dcls=set(r["key"].split(".")[0] for r in pred if r["dormant"])
for side in ("client","server"):
    for c in sorted(dcls):
        for h in hits.get((side,c),[]):
            if any("*" in s for s in h["sel"]): print("WILD",side,c,h["mod"],h["type"],h["mixin"],h["handler"],h["sel"])
