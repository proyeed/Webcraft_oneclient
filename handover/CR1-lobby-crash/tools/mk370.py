"""CR1: write recipes\\370-CR1-crash-log.json from tools\\cr1.js.
370: the crash-safe Console log, prepended to the vault inline script (same target string as PP2's 360, so both edits
     land on one copy of that script) so it runs before the auth guard binds and freezes console.*.
371: LAG1 281's mod debug.log buffer keeps 20000 lines but did not cap a line's length; cap each kept line at 2000 chars
     (the Console copy, printed only with ?moddebugconsole, is unchanged)."""
import json, os
D = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
src = open(os.path.join(D, 'tools', 'cr1.js'), encoding='utf-8').read().strip()
assert '@@' not in src
A = '(H=>{"use strict";if(!(!H||H.__webcraftAuthGuard&&H.__webcraftAuthVault)){'
B = 'out:function(r){lines.push(r);'
rec = [
    {"id": "CR1-370-crash-safe-console-log", "target": "inline:webcraft-auth-vault-v1", "anchor": A,
     "replacement": src + "\n" + A, "count": 1,
     "_note": "CR1 (it_99457f47). Source: CR1-lobby-crash\\tools\\cr1.js. Records only; console calls pass through unchanged."},
    {"id": "CR1-371-debuglog-line-cap", "target": "jvm:js_bridge.js", "anchor": B,
     "replacement": 'out:function(r){lines.push(r.length>2e3?r.slice(0,2e3)+" \\u2026[cut "+(r.length-2e3)+" chars]":r);',
     "count": 1,
     "_note": "CR1: bound LAG1 281's debug.log buffer by size too (20000 lines x 2000 chars at most)."},
]
os.makedirs(os.path.join(D, 'recipes'), exist_ok=True)
json.dump(rec, open(os.path.join(D, 'recipes', '370-CR1-crash-log.json'), 'w', encoding='utf-8'), indent=1)
print('wrote 370 with', len(src), 'chars of cr1.js')
