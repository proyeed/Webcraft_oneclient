exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
z=mods["polyplus"]["zip"]
cf=CF(z.read("org/polyfrost/polyplus/compat/ModConfigDefaults.class"))
print([c[1] for c in cf.cp if c and c[0]=="utf8" and ("mixin." in c[1] or "modernfix" in c[1] or "=" in c[1])])
z=mods["modernfix"]["zip"]
for n in z.namelist():
    if n.endswith("ModernFixEarlyConfig.class"):
        cf=CF(z.read(n)); print([c[1] for c in cf.cp if c and c[0]=="utf8" and c[1].startswith("mixin.")])
