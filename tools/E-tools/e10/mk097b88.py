import json,subprocess
r=json.load(open('\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\097-early-ctor-weave.json',encoding='utf-8'))[0]
a70=r['anchor']; a88='(B=Vl(ee,{configs:te,side:re,say:ie,mixinCache:R.mixinCache})).arm()'
body=r['replacement'][len(a70)+1:]
assert body.endswith('(V,ee,Qa)')
body88=body[:-len('(V,ee,Qa)')]+'(B,ee,sn)'
out=[{"id":"E-early-ctor-weave","target":"jvm:js_translator.js","anchor":a88,"replacement":a88+','+body88,"count":1}]
import os
os.makedirs('\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes-b88',exist_ok=True)
json.dump(out,open('\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes-b88\\097-early-ctor-weave.b88.json','w',encoding='utf-8'),indent=1)
x=open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\B88-beta88\build\x-out\jvm\js_translator.js',encoding='utf-8',errors='replace').read()
print('anchor in B88 preview translator:',x.count(a88))
i=x.find('function sn(e){let ue=oe(e)'); print('sn is the class parser:', i>0)
