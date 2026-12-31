exec(open("scan.py").read().split("# ---------- mixins ----------")[0])
print([ (k,v["origin"]) for k,v in mods.items() if "poly" in k.lower()][:30])
def dump(mid, path):
    z=mods[mid]["zip"]; cf=CF(z.read(path))
    for md in cf.methods:
        for t,v in cf.annotations(md["attrs"]):
            if "injection" in t or "mixinextras" in t: print(mid, md["name"], t.split("/")[-1], json.dumps(v, default=str)[:600])
dump("lithium","net/caffeinemc/mods/lithium/mixin/entity/equipment_tracking/enchantment_ticking/LivingEntityMixin.class")
dump("servercore","me/wesley1808/servercore/mixin/features/activation_range/ServerLevelMixin.class")
