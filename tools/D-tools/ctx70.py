import sys
t = open(sys.argv[1], encoding='utf-8').read()
needles = [
    ('8', 'function Ie(t,a,e){if(!t||t.length<12', 120, 400),
    ('10', 't.subarray(l+3,h));(0<=g.indexOf("', 200, 200),
    ('11', 'function xt(e){if(!e)return null;', 0, 300),
    ('17', '._resolveClassNoInit(z._getClassName(i));', 200, 200),
    ('18', '===e.__samMethodMap&&void 0===e.__proxyHandler?', 100, 200),
    ('19', 'R._invalidateCaches(!1),a}function', 100, 200),
    ('19b', '._invalidateCaches(!1),a}function', 100, 200),
    ('30', '"KEYBOARD","Lcom/mojang/blaze3d/platform/InputConstants$Type;");return e.invokeSpecial(t,A.name,"<init>",', 100, 100),
    ('31', '"(Ljava/lang/String;)[B",function(e){var t,a=', 0, 500),
    ('37', '["fabric-api:module-lifecycle"])', 100, 300),
    ('39', 'Could not find adapter', 200, 200),
    ('43', 'intermediary:v?T.intermediary:null,', 300, 200),
    ('wrapException', 'wrapException', 200, 300),
]
for tag, nd, b, a in needles:
    n = t.count(nd); i = t.find(nd)
    print('=== %s count=%d @%d' % (tag, n, i))
    if i >= 0: print(t[max(0, i - b):i + len(nd) + a])
