exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
for mid,rec in mods.items():
    if not mid.startswith("c2me"): continue
    z=rec["zip"]
    for n in z.namelist():
        try: b=z.z.read(n)
        except Exception: continue
        if b"gcFreeChunkSerializer" in b or (b"architectury" in b and not n.endswith(".png")):
            print(mid, rec["origin"], n, len(b))
            if not n.endswith(".class"): print(b.decode("utf-8","replace")[:800])
