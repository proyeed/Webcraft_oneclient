"""Build 030 recipe JSON from hook-accessor-ifaces.js. usage: mkrecipe.py <out.json>"""
import json, sys, subprocess
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
s = open(ET + r'\hook-accessor-ifaces.js', encoding='utf-8').read()
body = ''.join(l.strip() if not l.strip().startswith('//') else '' for l in s.splitlines())
anchor = '(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()'
open(ET + r'\chk.js', 'w', encoding='utf-8').write('function f(V,ee,Qa){0' + body + '}')
rc = subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', ET + r'\chk.js'])
if rc: sys.exit('syntax error')
json.dump([{"id": "E-accessor-ifaces-early-classes", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": anchor + body,
            "binds": {"Qa": "function Qa(e){let ue=oe(e),t=null,ce=0;"}}], open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(body))
