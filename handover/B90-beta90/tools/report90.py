"""report90.py: re-port the P4 recipes that do not apply on beta.90 (7b25873), in B90\\p1\\recipes only.
- tr-mixin-cache-keys (#150 made the cache keys `let`): same regex for var|let.
- c2-ctor-wrapop-1/2/3/5: #154 (37be6ff) now handles static calls in ctor @WrapOperation (operandMethod isStaticCall,
  wrapper.isStatic, w.isStatic argument list). Dropped 2, 3 and 5 (upstream does the same). 1 is re-ported as a merge into
  upstream's own check: upstream handles virtual + static calls returning void with a virtual handler call; C2 also handled
  interface calls (185), a private (invokespecial, 183) handler call and non-void returns. 4 (return opcode by type) still applies.
- x4-text2speech-mixin-bytes: #151 added `madeClassBytes` next to `classBytes`; the X4 fallback goes after it.
"""
import json, os, re
B = os.path.dirname(os.path.dirname(os.path.abspath(__file__))); R = os.path.join(B, 'p1', 'recipes')
def load(f): return json.load(open(os.path.join(R, f), encoding='utf-8'))
def save(f, d): json.dump(d, open(os.path.join(R, f), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
X90 = open(os.path.join(B, 'tools', 'x90', 'jvm', 'js_translator.js'), encoding='utf-8').read()

# 1. cache keys
f = '01__010-v29-hooks-C.json'; d = load(f)
for r in d:
    if r['id'] == 'tr-mixin-cache-keys':
        r['regex'] = r'(var|let) (\w+)="v(\d+):"\+(\w+)\+":"\+(\w+),(\w+)="v(\d+):"\+'
        r['replacement'] = r'\1 \2="@@CACHE_TAG@@-v\3:"+\4+":"+\5,\6="@@CACHE_TAG@@-v\7:"+'
        r['_note_b90'] = '#150 48b8235 declares the keys with let'
save(f, d)

# 2. ctor wrapop
f = '03__040-ctor-wrapop.json'; d = load(f)
A = ('if(182===S||Y){var S=C[j-1],S=182===O[S]?u.cp[Ll(O,S+1)]:null,Q="Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;";'
     'if(S&&S.owner===u.name&&S.descriptor.endsWith(Q+")V")){var I=h.oldCp[Ll(f,g[o]+1)],X=0<=b&&h.callee?h.callee(I):null,'
     'Q=(Y?"(":"(L"+I.owner+";")+I.descriptor.slice(1,-2)+Q+")V";if(null!==X&&1===m[e+1][1]&&I.descriptor.endsWith(")V")&&')
assert X90.count(A) == 1, X90.count(A)
NEW = ('if(182===S||Y||185===S){var S=C[j-1],S=182===O[S]||183===O[S]?u.cp[Ll(O,S+1)]:null,Q="Lcom/llamalad7/mixinextras/injector/wrapoperation/Operation;";'
       'var I=S?h.oldCp[Ll(f,g[o]+1)]:null,__c2r=I?I.descriptor.slice(I.descriptor.indexOf(")")+1):"V";'
       'if(S&&I&&S.owner===u.name&&S.descriptor.endsWith(Q+")"+__c2r)){var X=0<=b&&h.callee?h.callee(I):null,'
       'Q=(Y?"(":"(L"+I.owner+";")+I.descriptor.slice(1,I.descriptor.indexOf(")"))+Q+")"+__c2r;if(null!==X&&1===m[e+1][1]&&')
out = []
for r in d:
    if r['id'] in ('c2-ctor-wrapop-2', 'c2-ctor-wrapop-3', 'c2-ctor-wrapop-5'): continue
    if r['id'] == 'c2-ctor-wrapop-1':
        r = {'id': 'c2-ctor-wrapop-1', 'target': 'jvm:js_translator.js', 'anchor': A, 'replacement': NEW,
             '_note_b90': 'merged into #154 37be6ff ctor @WrapOperation check: adds interface calls (185), a private handler call (183) and non-void returns'}
    out.append(r)
save(f, out)

# 3. x4 text2speech mixin bytes
f = '40__U1-071-X4-text2speech.json'; d = load(f)
for r in d:
    if r['id'] == 'x4-text2speech-mixin-bytes':
        old_a, old_r = r['anchor'], r['replacement']
        assert old_r.startswith(old_a[:-len('C.classBytes(a))){')])
        k = old_r.index('C.classBytes(a)||') + len('C.classBytes(a)||'); e = old_r.rindex(')){')
        x4 = old_r[k:e]   # (globalThis.__x4T2SB||(...))(a)
        a90 = 'if(!(n=(n=K.classBytes(a))||"function"!=typeof K.madeClassBytes?n:K.madeClassBytes(a))){'
        assert X90.count(a90) == 1, X90.count(a90)
        r['anchor'] = a90
        r['replacement'] = 'if(!(n=((n=K.classBytes(a))||"function"!=typeof K.madeClassBytes?n:K.madeClassBytes(a))||' + x4 + ')){'
        r.pop('binds', None)
        r['_note_b90'] = 'after #151 c76008b madeClassBytes'
save(f, d)
print('ok')
