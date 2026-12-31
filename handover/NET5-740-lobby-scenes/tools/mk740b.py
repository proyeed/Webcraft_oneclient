# NET5: make recipe 740b from NET4's 740 (byte input B34S\inputs\r740). Only entry a (the helper) changes:
# net3Reach looks a callee's class up with net5Peek (already-defined classes only) instead of _resolveClassNoInit,
# which defines lazily registered classes, builds engine views and creates soft stubs as a side effect of a probe.
import json, sys, hashlib
src, dst = sys.argv[1], sys.argv[2]
R = json.load(open(src, encoding='utf-8'))
a = [x for x in R if x['id'] == 'NET4-740-a-helper'][0]
old = 'var C=l._resolveClassNoInit(e.owner);if(!C||C.isStub||C.isNative)continue;'
new = 'var C=net5Peek(l,e.owner);if(!C){st.cut=!0;continue}if(C.isStub||C.isNative)continue;'
assert a['replacement'].count(old) == 1, 'anchor in helper'
peek = ('/* NET5 (740b): the gate only LOOKS: a callee class that is not defined yet is not loaded, defined, engine-viewed or\n'
        '   soft-stubbed by the probe (it would be, through _resolveClassNoInit), and the miss is not remembered (st.cut). */\n'
        'function net5Peek(l,n){var D=l.definedClasses;if(!n||!D||"function"!=typeof D.get)return null;var k="function"==typeof l.resolveClassName?l.resolveClassName(n):n;return k&&Map.prototype.get.call(D,k)||null}\n')
a['replacement'] = a['replacement'].replace(old, new).replace('function net3Reach(l,c,m,d,st){', peek + 'function net3Reach(l,c,m,d,st){', 1)
assert a['replacement'].count('function net5Peek(') == 1
# the executor / task type checks: isInstanceOf resolves the class names it walks (stubs, engine views, pending classes)
isx = '!(a.isInstanceOf(x,uc+"ThreadPoolExecutor")||a.isInstanceOf(x,uc+"ForkJoinPool"))'
ist = 'if(a.isInstanceOf(n,uc+"FutureTask")||a.isInstanceOf(n,uc+"ForkJoinTask"))return null;'
assert a['replacement'].count(isx) == 1 and a['replacement'].count(ist) == 1
a['replacement'] = a['replacement'].replace(isx, '!(net5Is(a,x,uc+"ThreadPoolExecutor")||net5Is(a,x,uc+"ForkJoinPool"))').replace(ist, 'if(net5Is(a,n,uc+"FutureTask")||net5Is(a,n,uc+"ForkJoinTask"))return null;')
isfn = ('/* NET5: o is a T (class chain), walking only classes that are already native or defined */\n'
        'function net5Is(l,o,T){if(!o||"object"!=typeof o)return!1;var n="function"==typeof l._getClassName?l._getClassName(o):o.__cls,N=l.nativeClasses;for(var i=0;n&&i<64;i++){if(n===T)return!0;var C=N&&"function"==typeof N.get&&N.get(n)||net5Peek(l,n);if(!C)return!1;n=C.superName||null}return!1}\n')
a['replacement'] = a['replacement'].replace('function net3Reach(l,c,m,d,st){', isfn + 'function net3Reach(l,c,m,d,st){', 1)
a['why'] = a.get('why', '') + ' NET5 740b: net3Reach resolves callee classes with net5Peek (defined classes only, no side effects).'
json.dump(R, open(dst, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('wrote', dst, hashlib.sha256(open(dst, 'rb').read()).hexdigest().upper())

