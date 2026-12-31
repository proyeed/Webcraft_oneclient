import sys,os
sys.path.insert(0,'.')
import srcport as S, json
f=sys.argv[1]
S.port(f,'jvm:js_translator.js',sys.argv[2],'A2-plugin-accessors-hold-keptmesh',dry=False) if False else None
new=S.port(f,'jvm:js_translator.js',sys.argv[2],'A2-plugin-accessors-hold-keptmesh',dry=True)
open(os.path.join(S.B,'verify','try.js'),'w',encoding='utf-8',newline='').write(new)
S.minify(os.path.join(S.B,'verify','try.js'),os.path.join(S.B,'verify','try.min.js'))
m=open(os.path.join(S.B,'verify','try.min.js'),encoding='utf-8').read()
i=m.find('"string"==typeof'); 
import re
for x in re.finditer(r'\.plugin\.trim\(\)\)try',m): print('GOT:',m[x.start()-200:x.start()+900]); break
ch=S.chain('jvm:js_translator.js'); R=ch['before']['A2-plugin-accessors-hold-keptmesh']
r=[x for x in json.load(open(sys.argv[2],encoding='utf-8')) if x['id']=='A2-plugin-accessors-hold-keptmesh'][0]
Ra,_=S.apply_recipe(R,r,S.SUBST)
for x in re.finditer(r'\.plugin\.trim\(\)\)try',Ra): print('WANT:',Ra[x.start()-200:x.start()+900]); break
