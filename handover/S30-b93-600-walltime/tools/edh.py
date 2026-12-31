"""S30: one-off edit of the copied S29 harness: S30_LEAN=1 skips the _callFound counter wrapper (timing runs), bridge from src\\b31L,
and prints globalThis.__s30 (per-method __s29Ok call counts from a counting translator made by mkcnt.py) when present."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h600.js')
t = open(p, encoding='utf-8').read()
a = 'rt._callFound = function (n, y, I, d) {'
assert t.count(a) == 1
t = t.replace(a, 'if (!process.env.S30_LEAN) ' + a)
b = "process.env.S29_SRC || 's28L'"
assert t.count(b) == 1
t = t.replace(b, "process.env.S29_SRC || 'b31L'")
c = 'const ms = Date.now() - t1;'
assert t.count(c) == 1
t = t.replace(c, c + "\nif (globalThis.__s30) { const L = [...globalThis.__s30].map(([m, v]) => [m.__s30n, v.n, v.t, m.__s29c ? (m.__s29c.dead ? 'dead' : 'E' + m.__s29c.E.length + ':' + m.__s29c.E.map(e => (e.ok ? '+' : '-') + e.G.length).join('')) : 'none']).sort((x, y) => y[1] - x[1]); console.log('S30CNT total', L.reduce((s, x) => s + x[1], 0), 'true', L.reduce((s, x) => s + x[2], 0)); for (const x of L.slice(0, 40)) console.log('S30CNT', JSON.stringify(x)); }")
open(p, 'w', encoding='utf-8').write(t)
print('ok')
