# HOOK1: recover the dormant-hook list offline.
# Reads the dormant rules carried by the b93-32 translator (Ra = method rules, Pa = call-site rules),
# scans every mixin in the mod set the T29 run seeded (140 pack jars, with the pack's fabric-api
# replaced by Webcraft's own fabric-api 0.169.0+26.3, plus the stand-ins jar), and predicts which
# rule methods the translator parks: a rule method is parked when every mixin injector that changes
# it comes from one of the rule's allowed Fabric API modules (dormantGroupFor / solelyFabricMixin).
import io, json, os, re, struct, sys, zipfile
from collections import defaultdict

HO = r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover"
OUT = os.path.join(HO, "HOOK1-dormant-hooks", "out")
PACK = r"C:\Users\JJ\Desktop\OneClient_Decompile\input_mods"
FAPI = r"C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\fabric-api.jar"
STANDINS = os.path.join(HO, "FRZ1-msdf-glyph-sdf", "webcraft-awt-standins.jar")

# ---------- rules ----------
src = open(os.path.join(OUT, "rules-b32L.js.txt"), encoding="utf-8").read()
ra_txt = src[len("Ra=new Map("):src.index("),Pa=new Map(")]
pa_txt = src[src.index("),Pa=new Map(") + len("),Pa=new Map("):src.rindex(")")]
def js2json(s):
    return json.loads(s.replace("{g:", '{"g":').replace(",m:", ',"m":'))
RA = js2json(ra_txt)
PA = js2json(pa_txt)

# ---------- class file parsing ----------
class CF:
    def __init__(self, b):
        self.b = b; self.p = 10
        n = struct.unpack(">H", b[8:10])[0]
        self.cp = [None] * n
        i = 1
        while i < n:
            t = b[self.p]; self.p += 1
            if t == 1:
                l = self.u2(); self.cp[i] = ("utf8", b[self.p:self.p + l].decode("utf-8", "replace")); self.p += l
            elif t in (3, 4): self.cp[i] = ("int", self.u4())
            elif t in (5, 6): self.cp[i] = ("long", b[self.p:self.p + 8]); self.p += 8; i += 1
            elif t == 7: self.cp[i] = ("class", self.u2())
            elif t == 8: self.cp[i] = ("str", self.u2())
            elif t in (9, 10, 11, 12): self.cp[i] = ("ref", self.u2(), self.u2())
            elif t == 15: self.p += 3
            elif t == 16: self.p += 2
            elif t in (17, 18): self.p += 4
            elif t in (19, 20): self.p += 2
            else: raise ValueError("cp tag %d" % t)
            i += 1
        self.p += 2
        self.name = self.cls(self.u2()); self.p += 2
        ni = self.u2(); self.p += 2 * ni
        self.fields = [self.member() for _ in range(self.u2())]
        self.methods = [self.member() for _ in range(self.u2())]
        self.attrs = self.attributes()
    def u2(self):
        v = struct.unpack(">H", self.b[self.p:self.p + 2])[0]; self.p += 2; return v
    def u4(self):
        v = struct.unpack(">I", self.b[self.p:self.p + 4])[0]; self.p += 4; return v
    def utf(self, i): return self.cp[i][1]
    def cls(self, i): return self.utf(self.cp[i][1])
    def member(self):
        self.p += 2; name = self.utf(self.u2()); desc = self.utf(self.u2())
        return {"name": name, "desc": desc, "attrs": self.attributes()}
    def attributes(self):
        out = {}
        for _ in range(self.u2()):
            n = self.utf(self.u2()); l = self.u4()
            out[n] = self.b[self.p:self.p + l]; self.p += l
        return out
    def annotations(self, attrs):
        res = []
        for key in ("RuntimeInvisibleAnnotations", "RuntimeVisibleAnnotations"):
            if key in attrs:
                r = Ann(self, attrs[key]); n = r.u2()
                for _ in range(n): res.append(r.ann())
        return res

class Ann:
    def __init__(self, cf, b): self.cf = cf; self.b = b; self.p = 0
    def u2(self):
        v = struct.unpack(">H", self.b[self.p:self.p + 2])[0]; self.p += 2; return v
    def ann(self):
        t = self.cf.utf(self.u2()); vals = {}
        for _ in range(self.u2()):
            k = self.cf.utf(self.u2()); vals[k] = self.ev()
        return (t, vals)
    def ev(self):
        tag = chr(self.b[self.p]); self.p += 1
        if tag in "BCDFIJSZ": i = self.u2(); return self.cf.cp[i][1] if self.cf.cp[i] else None
        if tag == "s": return self.cf.utf(self.u2())
        if tag == "e": self.u2(); return self.cf.utf(self.u2())
        if tag == "c": return self.cf.utf(self.u2())
        if tag == "@": return self.ann()
        if tag == "[": return [self.ev() for _ in range(self.u2())]
        raise ValueError(tag)

INJ = {
 "Lorg/spongepowered/asm/mixin/injection/Inject;": "Inject",
 "Lorg/spongepowered/asm/mixin/injection/Redirect;": "Redirect",
 "Lorg/spongepowered/asm/mixin/injection/ModifyArg;": "ModifyArg",
 "Lorg/spongepowered/asm/mixin/injection/ModifyArgs;": "ModifyArgs",
 "Lorg/spongepowered/asm/mixin/injection/ModifyVariable;": "ModifyVariable",
 "Lorg/spongepowered/asm/mixin/injection/ModifyConstant;": "ModifyConstant",
 "Lcom/llamalad7/mixinextras/injector/ModifyExpressionValue;": "ModifyExpressionValue",
 "Lcom/llamalad7/mixinextras/injector/ModifyReturnValue;": "ModifyReturnValue",
 "Lcom/llamalad7/mixinextras/injector/ModifyReceiver;": "ModifyReceiver",
 "Lcom/llamalad7/mixinextras/injector/wrapoperation/WrapOperation;": "WrapOperation",
 "Lcom/llamalad7/mixinextras/injector/WrapWithCondition;": "WrapWithCondition",
 "Lcom/llamalad7/mixinextras/injector/v2/WrapWithCondition;": "WrapWithCondition",
 "Lcom/llamalad7/mixinextras/injector/wrapmethod/WrapMethod;": "WrapMethod",
}
OVERWRITE = "Lorg/spongepowered/asm/mixin/Overwrite;"

# ---------- Webcraft source ports carried by the page (bytes-equal original -> ported) ----------
import base64
PORTS = defaultdict(list)
USE_PORTS = os.environ.get("HOOK1_NOPORTS") != "1"
if USE_PORTS:
    for e in json.load(open(os.path.join(OUT, "source-ports-b32L.json"))):
        PORTS[e["length"]].append(e)
PORTS_USED = []
def ported(b):
    for e in PORTS.get(len(b), ()):
        if "ob" not in e: e["ob"] = base64.b64decode(e["original"])
        if e["ob"] == b:
            PORTS_USED.append(e["name"]); return base64.b64decode(e["ported"])
    return b
class PZ:
    def __init__(self, z): self.z = z
    def namelist(self): return self.z.namelist()
    def read(self, n): return ported(self.z.read(n))

# ---------- lenient JSON (Mixin and Fabric read JSON5-ish files: comments, trailing commas) ----------
def jload(b):
    t = b.decode("utf-8-sig", "replace")
    try: return json.loads(t, strict=False)
    except Exception: pass
    t = re.sub(r'"(?:\\.|[^"\\])*"|//[^\n]*|/\*.*?\*/', lambda m: m.group(0) if m.group(0).startswith('"') else "", t, flags=re.S)
    t = re.sub(r",(\s*[\]}])", r"\1", t)
    return json.loads(t, strict=False)
CFG_FAIL = []

# ---------- mod set ----------
def ver_key(v):
    return [int(x) if x.isdigit() else x for x in re.split(r"[.+\-]", v or "0")]

mods = {}  # id -> record (newest wins, as the engine loader does)
def add_jar(zbytes, origin, depth=0):
    try: z = zipfile.ZipFile(io.BytesIO(zbytes))
    except Exception: return
    names = set(z.namelist())
    if "fabric.mod.json" not in names: return
    try: fmj = jload(z.read("fabric.mod.json"))
    except Exception as e: print("bad fmj", origin, e); return
    mid = fmj.get("id"); ver = str(fmj.get("version", "0"))
    if os.path.basename(origin).startswith("fabric-api-0.161"): return  # replaced by Webcraft's 0.169.0+26.3
    rec = {"id": mid, "version": ver, "origin": origin, "env": fmj.get("environment", "*"), "zip": PZ(z),
           "mixins": fmj.get("mixins", []) or []}
    old = mods.get(mid)
    if old is None or ver_key(ver) > ver_key(old["version"]): mods[mid] = rec
    for j in fmj.get("jars", []) or []:
        f = j.get("file") if isinstance(j, dict) else j
        if f in names: add_jar(z.read(f), origin + "!/" + f, depth + 1)

for fn in sorted(os.listdir(PACK)):
    if fn.endswith(".jar"): add_jar(open(os.path.join(PACK, fn), "rb").read(), fn)
add_jar(open(FAPI, "rb").read(), "webcraft fabric-api.jar (0.169.0+26.3)")
if os.path.exists(STANDINS): add_jar(open(STANDINS, "rb").read(), "webcraft-awt-standins.jar")

OUT_OF_SCOPE = {"sodium", "sodium-extra", "iris", "sspb"}

# ---------- mixin config plugins that switch mixins by option (the mod's own logic, as on a PC) ----------
def lithium_options():
    z = mods["lithium"]["zip"]; opt = {}
    for l in z.read("assets/lithium/lithium-mixin-config-default.properties").decode().splitlines():
        if "=" in l and not l.startswith("#"): k, v = l.split("=", 1); opt[k.strip()] = v.strip() == "true"
    return opt
LITH = lithium_options()
# ModernFix: PolyPlus ModConfigDefaults writes modernfix-mixins.properties before ModernFix reads it
# (t29L line 34 "Applied 4 default modernfix-mixins.properties settings"; values from javap of ModConfigDefaults),
# and c2me overrides 4 options (t29L lines 189-192).
MFX = {"mixin.perf.dynamic_entity_renderers": False, "mixin.perf.dynamic_resources": False,
       "mixin.perf.faster_item_rendering": True, "mixin.feature.spam_thread_dump": False,
       "mixin.perf.release_protochunks": False, "mixin.bugfix.paper_chunk_patches": False,
       "mixin.perf.cache_strongholds": False, "mixin.bugfix.chunk_deadlock": False}
def plugin_off(mid, mixin):
    if mid == "lithium":
        rel = mixin.split("/lithium/mixin/", 1)[1].split("/")[:-1]
        for i in range(1, len(rel) + 1):
            if LITH.get("mixin." + ".".join(rel[:i])) is False: return "lithium option mixin.%s=false (default)" % ".".join(rel[:i])
    if mid == "modernfix":
        rel = mixin.split("/mixin/", 1)[1].split("/")[:-1]
        for i in range(1, len(rel) + 1):
            if MFX.get("mixin." + ".".join(rel[:i])) is False: return "modernfix option mixin.%s=false" % ".".join(rel[:i])
    return None

# ---------- mixins ----------
hits = defaultdict(list)  # (side, class) -> list of injector records
for mid, rec in mods.items():
    z = rec["zip"]
    for m in rec["mixins"]:
        cfgname = m if isinstance(m, str) else m.get("config")
        cenv = "*" if isinstance(m, str) else m.get("environment", "*")
        try: cfg = jload(z.read(cfgname))
        except Exception as e: CFG_FAIL.append((mid, cfgname, str(e))); continue
        pkg = cfg.get("package", "")
        lists = [("common", cfg.get("mixins") or []), ("client", cfg.get("client") or []), ("server", cfg.get("server") or [])]
        for kind, lst in lists:
            for mc in lst:
                path = (pkg + "." + mc).replace(".", "/") + ".class"
                try: cf = CF(z.read(path))
                except Exception: continue
                targets = []
                for t, v in cf.annotations(cf.attrs):
                    if t == "Lorg/spongepowered/asm/mixin/Mixin;":
                        targets += [x[1:-1] if x.startswith("L") else x for x in v.get("value", [])]
                        targets += [x.replace(".", "/") for x in v.get("targets", [])]
                sides = []
                for side in ("client", "server"):
                    if rec["env"] not in ("*", side) and not (rec["env"] == "client" and side == "client"): continue
                    if cenv not in ("*", side): continue
                    if kind == "client" and side != "client": continue
                    if kind == "server" and side != "server": continue
                    sides.append(side)
                for md in cf.methods:
                    for t, v in cf.annotations(md["attrs"]):
                        typ = INJ.get(t) or ("Overwrite" if t == OVERWRITE else None)
                        if typ is None: continue
                        sels = v.get("method", []) if typ != "Overwrite" else [md["name"] + md["desc"]]
                        if isinstance(sels, str): sels = [sels]
                        for tg in targets:
                            for side in sides:
                                hits[(side, tg)].append({"mod": mid, "mixin": cf.name, "cfg": cfgname, "handler": md["name"],
                                                         "type": typ, "sel": sels})

def sel_matches(sel, name, desc):
    s = sel
    if s.startswith("L") and ";" in s: s = s[s.index(";") + 1:]
    s = s.split(":")[0] if "(" not in s else s
    if "(" in s:
        n, d = s[:s.index("(")], s[s.index("("):]
        return "exact" if (n == name and d == desc) else None  # Mixin selects by descriptor when one is given
    if s == name: return "exact"
    if "*" in s: return None  # wildcard: changes the method only where its @At matches; checked by hand (see HANDOVER)
    return None

rows = []
for key, rule in RA:
    cls, meth = key.split(".", 1)
    name, desc = meth[:meth.index("(")], meth[meth.index("("):]
    for side in ("client", "server"):
        injs = []
        for h in hits.get((side, cls), []):
            for s in h["sel"]:
                m = sel_matches(s, name, desc)
                if m: injs.append(dict(h, match=m, selector=s)); break
        if not injs: continue
        allowed = rule["m"]
        for i in injs: i["off"] = plugin_off(i["mod"], i["mixin"])
        injs = [i for i in injs if i["mod"] not in OUT_OF_SCOPE and not i["off"]]  # Iris/Sodium/Sodium Extra/SSPB do not run in Webcraft; plugin-disabled mixins are not applied
        if not injs: continue
        foreign = [i for i in injs if i["mod"] not in allowed]
        overw = [i for i in injs if i["type"] == "Overwrite"]
        rows.append({"side": side, "key": key, "group": rule["g"], "allowed": allowed,
                     "dormant": not foreign and not overw, "injectors": injs, "foreign": [f["mod"] for f in foreign]})

json.dump(rows, open(os.path.join(OUT, "predicted.json"), "w"), indent=1)
for side in ("client", "server"):
    d = [r for r in rows if r["side"] == side and r["dormant"]]
    print("%s: rules touched %d, predicted dormant %d" % (side, len([r for r in rows if r["side"] == side]), len(d)))
    for r in rows:
        if r["side"] != side: continue
        print("  %s %-24s %s %s" % ("D" if r["dormant"] else "-", r["group"], r["key"][:150],
              "" if r["dormant"] else "foreign=" + ",".join(sorted(set(r["foreign"])))))
print("mods", len(mods), "client-env", len([m for m in mods.values() if m["env"] in ("*", "client")]),
      "server-env", len([m for m in mods.values() if m["env"] in ("*", "server")]))
print("config files that failed to parse:", CFG_FAIL)
print("site rules (Pa)", len(PA), "method rules (Ra)", len(RA), "source ports applied", len(set(PORTS_USED)), "of", sum(len(v) for v in PORTS.values()))
