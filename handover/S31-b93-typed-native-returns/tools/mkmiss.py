"""S30 (diagnosis only): copy of a translator that counts getfield inline-cache misses in _s1GetFieldIC per
(field owner.name, receiver class) and per site object; h600.js prints globalThis.__s30m. usage: mkmiss.py in.js out.js"""
import sys
t = open(sys.argv[1], encoding='utf-8').read()
a = 'if(null!=e&&"object"==typeof e&&"string"==typeof e.__cls&&!this._deferInvalidate){var ce=this._cacheEpoch,fe=this._fieldLayoutEpoch,t=o.owner'
assert t.count(a) == 1
cnt = ('{var __M=globalThis.__s30m||(globalThis.__s30m=new Map),__k=o.owner+"."+o.name+" <- "+(e&&e.__cls)+(o.__s1f?" (had "+o.__s1f.c+")":" (empty)");__M.set(__k,(__M.get(__k)||0)+1)}')
t = t.replace(a, cnt + a, 1)
open(sys.argv[2], 'w', encoding='utf-8').write(t)
print('ok', sys.argv[2])
