import json, os, zipfile, io, subprocess
OUT=r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\HOOK1-dormant-hooks\out"
pred=json.load(open(OUT+"/predicted.json"))
need=set(); rowsout=[]
for r in pred:
    if not r["dormant"]: continue
    for i in r["injectors"]:
        need.add((i["mod"], i["mixin"]))
        rowsout.append((r["side"], r["group"], r["key"], i["mod"], i["mixin"], i["handler"], i["type"]))
json.dump(rowsout, open(OUT+"/dormant-injectors.json","w"), indent=0)
fz=zipfile.ZipFile(r"C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src\build\mod-engine\fabric-api.jar")
os.makedirs(OUT+"/fapi",exist_ok=True)
for n in fz.namelist():
    if n.startswith("META-INF/jars/") and n.endswith(".jar"):
        open(OUT+"/fapi/"+os.path.basename(n),"wb").write(fz.read(n))
cp=";".join(OUT+"/fapi/"+f for f in os.listdir(OUT+"/fapi"))
open(OUT+"/fapi-cp.txt","w").write(cp)
jp=r"C:\Program Files\Eclipse Adoptium\jdk-25.0.5.8-hotspot\bin\javap.exe"
os.makedirs(OUT+"/javap",exist_ok=True)
for mod,mx in sorted(need):
    o=subprocess.run([jp,"-c","-p","-cp",cp,mx.replace("/",".")],capture_output=True,text=True)
    open(OUT+"/javap/"+mx.split("/")[-1]+".txt","w").write(o.stdout+o.stderr)
    print(mod, mx, len(o.stdout))
