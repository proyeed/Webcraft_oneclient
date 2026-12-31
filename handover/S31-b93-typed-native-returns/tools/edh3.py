"""S30: h600.js prints globalThis.__s30m (getfield IC misses from a mkmiss.py translator) when present."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h600.js')
t = open(p, encoding='utf-8').read()
b = "__fr('after');"
assert t.count(b) == 1
t = t.replace(b, b + "\nif (globalThis.__s30m) { const L = [...globalThis.__s30m].sort((x, y) => y[1] - x[1]); console.log('S30MISS total', L.reduce((s, x) => s + x[1], 0)); for (const x of L.slice(0, 25)) console.log('S30MISS', x[1], x[0]); }", 1)
open(p, 'w', encoding='utf-8').write(t)
print('ok')
