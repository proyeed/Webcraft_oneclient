"""S30: h600.js prints S30CHK (from a mkchk.py translator) when present: __s3Chk re-walks and __s3V version changes."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h600.js')
t = open(p, encoding='utf-8').read()
b = "__fr('after');"
assert t.count(b) == 1
t = t.replace(b, b + "\nif (globalThis.__s30v) { console.log('S30CHK rewalks', globalThis.__s30k | 0, 'versionChanges', globalThis.__s30v.length); for (const x of globalThis.__s30v.slice(-12)) console.log('S30CHK', JSON.stringify(x)); }", 1)
open(p, 'w', encoding='utf-8').write(t)
print('ok')
