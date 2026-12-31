exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
z=mods["lithium"]["zip"]
for f in ("assets/lithium/lithium-mixin-config-default.properties","assets/lithium/lithium-mixin-config-dependencies.properties"):
    t=z.read(f).decode()
    print("==",f); print("\n".join(l for l in t.splitlines() if l and not l.startswith("#") and ("block_tracking" in l or "random_block_ticking" in l or "ai.pathing" in l or "enchantment_ticking" in l or "equipment_tracking" in l or "chunk_ticking" in l or "=false" in l)))
