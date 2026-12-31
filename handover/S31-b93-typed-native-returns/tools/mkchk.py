"""S30 (diagnosis only): counting copy of a translator: how often __s3Chk walks a method again (past its version
check), and every change of the __s3V class version (value + ms). h600.js prints S30CHK. usage: mkchk.py in.js out.js"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
a = 'function __s3Chk(l,c,m,d,stk){var v=__s3V(l);if(m.__s3v===v)return m.__s3r;'
assert t.count(a) == 1
t = t.replace(a, a + 'globalThis.__s30k=(globalThis.__s30k|0)+1;', 1)
b = 'function __s3V(l){var a=l.definedClasses,b=l.nativeClasses;return(a&&a.size|0)*65536+(b&&b.size|0)}'
assert t.count(b) == 1
t = t.replace(b, 'function __s3V(l){var a=l.definedClasses,b=l.nativeClasses,r=(a&&a.size|0)*65536+(b&&b.size|0),q=globalThis.__s30v||(globalThis.__s30v=[]);'
              'q.length&&q[q.length-1][0]===r||q.push([r,Date.now()%1e6,new Error().stack.split("\\n").slice(2,5).map(function(s){return s.trim().slice(3,40)}).join(" < ")]);return r}', 1)
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print('ok', sys.argv[2])
