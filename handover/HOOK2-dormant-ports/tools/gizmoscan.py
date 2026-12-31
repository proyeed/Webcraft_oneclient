# Which pack jars (and nested jars) name the always-on-top gizmo fill paths in their class files?
import zipfile, io, glob, sys
NEEDLES = [b"alwaysOnTopGizmos", b"submitGizmoPrimitives", b"DrawableGizmoPrimitives", b"SubmitRenderPhase"]
jars = glob.glob(r"C:\Users\JJ\Desktop\OneClient_Decompile\input_mods\*.jar") + [
    r"C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\fabric-api.jar"]
def scan(name, z, depth=0):
    for n in z.namelist():
        if n.endswith(".jar") and depth < 2:
            try: scan(name + "!" + n, zipfile.ZipFile(io.BytesIO(z.read(n))), depth + 1)
            except Exception: pass
        elif n.endswith(".class"):
            b = z.read(n)
            hit = [x.decode() for x in NEEDLES if x in b]
            if hit: print(name.split("\\")[-1], n, hit)
print("jars", len(jars))
for j in jars:
    try: scan(j, zipfile.ZipFile(j))
    except Exception as x: print("skip", j, x)
