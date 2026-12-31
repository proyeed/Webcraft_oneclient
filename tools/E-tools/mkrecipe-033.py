"""Build recipe 033 (background threads progress while the main thread is blocked) from hook-bg-progress.js.
usage: mkrecipe-033.py <out.json>. Same anchor as 030 (after the mixin transformer is armed, once per translator: client and server)."""
import json, sys, subprocess
ET = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\E-tools'
s = open(ET + r'\hook-bg-progress.js', encoding='utf-8').read()
body = ''.join(l.strip() if not l.strip().startswith('//') else '' for l in s.splitlines())
anchor = '(V=Nl(ee,{configs:te,side:re,say:ie,mixinCache:B.mixinCache})).arm()'
open(ET + r'\chk033.js', 'w', encoding='utf-8').write('function f(V,ee){0' + body + '}')
if subprocess.call([r'C:\Users\JJ\AppData\Local\Kiro-Cli\node.exe', '--check', ET + r'\chk033.js']): sys.exit('syntax error')
json.dump([{"id": "E-bg-threads-progress", "target": "jvm:js_translator.js", "anchor": anchor, "replacement": anchor + body}],
          open(sys.argv[1], 'w', encoding='utf-8'), indent=1)
print('ok', len(body))
