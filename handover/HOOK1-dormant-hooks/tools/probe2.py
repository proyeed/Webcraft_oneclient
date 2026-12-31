exec(open("scan.py").read().split("rows = []")[0])
for k,v in hits.items():
    for h in v:
        if "trackTickTime" in h["handler"] or "getReloadExecutor" in h["handler"]: print(k,h)
z=mods["modernfix"]["zip"]
print([n for n in z.namelist() if n.endswith(".json")][:40])
print(mods["modernfix"]["mixins"], mods["modernfix"]["origin"])
