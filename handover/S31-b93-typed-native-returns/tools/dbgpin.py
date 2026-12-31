"""S31 diagnosis only: copy of a 610 translator whose pin-mismatch warning also prints the installed text. usage: dbgpin.py in.js out.js"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
a = 'console.warn("[S31] pinned native body changed, typed return off: "+q)'
assert t.count(a) == 1
t = t.replace(a, 'console.warn("[S31] pinned native body changed, typed return off: "+q+" GOT "+Function.prototype.toString.call(F).slice(0,300)+" KEY "+k)')
open(sys.argv[2], 'w', encoding='utf-8').write(t)
