exec(open("scan.py",encoding="utf-8-sig").read().split("# ---------- mixins ----------")[0])
z=mods["polyplus"]["zip"]
for n in z.namelist():
    if "modernfix" in n.lower() or "defaults" in n.lower(): print(n)
for n in z.namelist():
    if "modernfix" in n.lower() and not n.endswith(".class"): print("----",n); print(z.read(n).decode("utf-8","replace")[:1500])
