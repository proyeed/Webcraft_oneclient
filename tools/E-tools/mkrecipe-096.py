# E9: builds recipe 096 from hook-guirenderer-range.js
import json,subprocess,sys
ET=r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
anchor='(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()'
body=open(ET+r'\hook-guirenderer-range.js',encoding='utf-8').read()
body=''.join(l for l in body.splitlines(True) if not l.lstrip().startswith('//')).replace('\n','')
open(ET+r'\chk096.js','w',encoding='utf-8').write('function z(V,ee){'+body+'}')
if subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe','--check',ET+r'\chk096.js']): sys.exit('syntax')
json.dump([{"id":"E-guirenderer-port-range-through-mixins","target":"jvm:js_translator.js","anchor":anchor,"replacement":anchor+','+body}],
  open('\\\\?\\C:\\Users\\JJ\\Documents\\Codex\\2026-12-08\\con\\work\\webcraft-E\\recipes\\096-guirenderer-port-range-through-mixins.json','w',encoding='utf-8'),indent=1)
print('ok',len(body))
