"""Build the TEST-ONLY wait-probe recipe from hook-wait-probe.js (same anchor as 030). usage: mkrecipe-wait.py <out.json>
Never part of a build list: only E-*-probe test builds use it."""
import json, sys, subprocess
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
s = open(ET + r'\hook-wait-probe.js', encoding='utf-8').read()
body = ''.join(l.strip() if not l.strip().startswith('//') else '' for l in s.splitlines())
anchor = '(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()'
open(ET + r'\chkw.js', 'w', encoding='utf-8').write('function f(V,ee){0' + body + '}')
rc = subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', ET + r'\chkw.js'])
if rc: sys.exit('syntax error')
json.dump([{"id": "E-TEST-wait-probe", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": anchor + body}],
          open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(body))
