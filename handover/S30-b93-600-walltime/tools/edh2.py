"""S30: add an S30_FAST=1 report to h600.js (needs --allow-natives-syntax): whether the runtime object and a few
class / method objects still have V8 fast properties before and after the run, and their property counts."""
import os
p = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'h600.js')
t = open(p, encoding='utf-8').read()
a = "globalThis.__s26dbg = !!process.env.S26_DBG; const t1 = Date.now();"
assert t.count(a) == 1
pre = ("const __F = process.env.S30_FAST ? new Function('o', 'return %HasFastProperties(o)') : null;\n"
       "function __fr(tag) { if (!__F) return; const c = rt._resolveClassNoInit('org/apache/lucene/util/BytesRef'), c2 = rt._resolveClassNoInit('org/apache/lucene/util/AttributeSource');"
       " const m = c2 && c2.methods ? (c2.methods instanceof Map ? [...c2.methods.values()][0] : Object.values(c2.methods)[0]) : null;"
       " console.log('S30FAST', tag, JSON.stringify({ rtFast: __F(rt), rtKeys: Object.keys(rt).length, clsFast: c ? __F(c) : null, clsKeys: c ? Object.keys(c).length : 0, cls2Fast: c2 ? __F(c2) : null, md: m ? __F(m) : null })); }\n"
       "__fr('before');\n")
t = t.replace(a, pre + a, 1)
b = 'const ms = Date.now() - t1;'
assert t.count(b) == 1
t = t.replace(b, b + "\n__fr('after');", 1)
open(p, 'w', encoding='utf-8').write(t)
print('ok')
