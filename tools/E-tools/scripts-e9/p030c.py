import json,subprocess
f='\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\030-accessor-ifaces.json'
d=json.load(open(f,encoding='utf-8')); r=d[0]['replacement']
a='const __why=[],__acc=new Set,__isAcc=mx=>{try{const b=V.classBytes(mx),c=b?Qa(b):null;return!!c&&0!=(512&c.accessFlags)&&(c.methods||[]).some(md=>__an(md,/mixin\\/gen\\/(Accessor|Invoker);?$/))}catch(x){return!1}};'
assert r.count(a)==1
b='const __why=[],__acc=new Set,__accK=new Map,__isAcc=mx=>{if(__accK.has(mx))return __accK.get(mx);try{const b=V.classBytes(mx),c=b?Qa(b):null;if(!c)return!1;const v=0!=(512&c.accessFlags)&&(c.methods||[]).some(md=>__an(md,/mixin\\/gen\\/(Accessor|Invoker);?$/));__accK.set(mx,v);return v}catch(x){return!1}};'
r=r.replace(a,b)
a2='for(const t of __ts){try{if(q.isAuthProtectedClass(t))continue;V.mixinsTargeting(t).some(__isAcc)&&__acc.add(t)}catch(x){}}'
assert r.count(a2)==1
r=r.replace(a2,'for(const t of __ts){try{if(q.isAuthProtectedClass(t))continue;V.mixinsTargeting(t).length&&__acc.add(t)}catch(x){}}')
a3='if(!d0){__acc.has(t)&&(__late.add(t),'
assert r.count(a3)==1
r=r.replace(a3,'if(!d0){V.mixinsTargeting(t).some(__isAcc)&&(__late.add(t),')
d[0]['replacement']=r
json.dump(d,open(f,'w',encoding='utf-8'),indent=1)
open(r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\chk030full.js','w',encoding='utf-8').write('function z(V,Nl,ee,te,re,ie,B,q,Qa){return '+r+'}')
print('node',subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe','--check',r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\chk030full.js']))
