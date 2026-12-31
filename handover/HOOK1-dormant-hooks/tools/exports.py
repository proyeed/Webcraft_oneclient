import json
t=open(r"C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B32-b93-32-build\src\b32L\jvm_js_translator.js",encoding="utf-8").read()
e=t.index("];const webcraftSourcePortsByLength")
s=t.rindex("webcraftSourcePorts=[",0,e)
arr=json.loads(t[s+len("webcraftSourcePorts="):e+1])
print(len(arr), list(arr[0].keys()))
json.dump(arr,open("../out/source-ports-b32L.json","w"))
