"""E10: build recipe 097 (E-early-ctor-weave) from hook-early-ctor-weave.js. usage: mkrecipe-097.py <out.json>
Same anchor as 030/033 (the mixin arm call); the class-file parser is bound by its first statement (binds), so
reapply.py names it on a newer beta (Qa on beta.70, sn on beta.88)."""
import json, subprocess, sys
E10 = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools\e10'
anchor = '(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()'
src = open(E10 + r'\hook-early-ctor-weave.js', encoding='utf-8').read()
body = ''.join(l for l in src.splitlines(True) if not l.lstrip().startswith('//')).replace('\n', '')
assert body.startswith('((V,q,parse)=>{') and body.endswith('})')
call = body + '(V,ee,Qa)'
open(E10 + r'\chk097.js', 'w', encoding='utf-8').write('function z(V,ee,Qa){' + call + '}')
if subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', E10 + r'\chk097.js']): sys.exit('syntax error')
json.dump([{"id": "E-early-ctor-weave", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": anchor + ',' + call,
            "binds": {"Qa": "function Qa(e){let ue=oe(e),t=null,ce=0;"}}], open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(call))
