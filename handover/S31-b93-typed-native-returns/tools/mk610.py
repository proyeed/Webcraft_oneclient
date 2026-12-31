"""S31: build recipe 610 (typed native returns), applied after 600b, jvm:js_translator.js only.
Base: scratch\\translator-600b.js (= b93-31 translator + 600b, made by S30's mk600b.py, copied here and re-made by tools\\mk600b.py).
Pins: tools\\pins610.json (installed source text of each pinned native, written by tools\\pins.js from the real b93-31 bridge).
env MUT610 = '' | flip | anyrecv | pin   (mutations, written to scratch only)
Output: recipes\\610-S31-typed-native-returns.json, scratch\\translator-610[-mut-X].js. Asserts every anchor x1."""
import json, os, sys, hashlib
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MUT = os.environ.get('MUT610', '')
tr = open(os.path.join(S, 'scratch', os.environ.get('S31_IN', 'translator-600b.js')), encoding='utf-8').read()
REAL = os.environ.get('S31_REAL', '') == '1'   # diagnosis only: the post-jar-load translator bodies, NOT proven; never written to recipes
PINS = json.load(open(os.path.join(S, 'tools', 'pins610-real.json' if REAL else 'pins610.json'), encoding='utf-8'))
AL, IT, LHM = 'java/util/ArrayList', 'java/util/Iterator', 'java/util/LinkedHashMap'
K_VAL = LHM + '.values()Ljava/util/Collection;'
K_ITR = AL + '.iterator()Ljava/util/Iterator;'
K_HN = IT + '.hasNext()Z'
K_NX = IT + '.next()Ljava/lang/Object;'
if REAL:
    AL, IT = LHM + '$LinkedValues', LHM + '$LinkedValueIterator'
    K_ITR = AL + '.iterator()Ljava/util/Iterator;'; K_HN = IT + '.hasNext()Z'; K_NX = IT + '.next()Ljava/lang/Object;'
assert sorted(PINS) == sorted([K_VAL, K_ITR, K_HN, K_NX])
P = dict(PINS)
if MUT == 'pin':   # pin mutation: the pinned text of values() differs from the installed body -> 610 must stay off for it
    P[K_VAL] = P[K_VAL][:-1] + ' ' + P[K_VAL][-1:]   # one extra space before the closing brace: any body change must switch the rule off
# typed returns: key (receiver class . method desc [#receiver tag]) -> [result class, result tag]
#   v = fresh ArrayList made by values(): __cls java/util/ArrayList, _arr = a JS array, no _subParent/_backingMap
#   i = fresh java/util/Iterator made by U(arr): _arr = that array, _idx = 0
TT = {K_VAL: [AL, 'v'], K_ITR + '#v': [IT, 'i']}
# natives allowed after a field-bound value (same rule as 600's __s29N), only for these exact receiver kinds
NN = {K_VAL: 1, K_ITR + '#v': 1, K_HN + '#i': 1, K_NX + '#i': 1}
FNS = (
 'var __s31P=' + json.dumps(P, separators=(',', ':')) + ',__s31T=' + json.dumps(TT, separators=(',', ':')) + ',__s31N=' + json.dumps(NN, separators=(',', ':')) + ',__s31o={};'
 'function __s31B(k){var b=k.indexOf("#");return b<0?k:k.slice(0,b)}'
 # environment stamp: -1 when a bridge alias renames the result classes (rule off), else 1 + mixin-init version
 'function __s31X(l){var W=l.__bridgeCtx,A=W&&W.aliases;return!W||"object"!=typeof W||A&&(A["' + AL + '"]||A["' + IT + '"])?-1:1+(globalThis.__wcMxInitVer|0)}'
 # true when making an object of class n runs no mixin field initialiser (same chain walk as the bridge's makeObj)
 'function __s31Mx(l,W,n){if(!W._hasMixinFieldInits)return!0;var M=W._mixinInitChainCache,i=M&&M[n],a,s,o,c,u;if(null===i)return!0;if(void 0!==i||!M)return!1;a=l.nativeClasses;if(!a||"function"!=typeof a.get)return!0;for(s=n,o={},c=0;s&&c++<16;){u=a.get(s);if(!u)break;if(u._mixinFieldInits&&u._mixinFieldInits.length)return!1;if(!u.superName||u.superName===s||"java/lang/Object"===u.superName)break;if(o[s])break;o[s]=1;s=u.superName}return!0}'
 'function __s31On(l,k,F,st){st.x=1;var q=__s31B(k),P=__s31P[q],W=l.__bridgeCtx;if(void 0===P||!F)return!1;if(Function.prototype.toString.call(F)!==P){__s31o[q]||(__s31o[q]=1,console.warn("[S31] pinned native body changed, typed return off: "+q));return!1}'
 'if(__s31X(l)<1||!__s31Mx(l,W,"' + AL + '")||!__s31Mx(l,W,"' + IT + '"))return!1;'
 'globalThis.__s31l||(globalThis.__s31l=1,console.info("[S31] background compiled leaves: typed returns of 4 pinned natives (LinkedHashMap.values, ArrayList.iterator, Iterator.hasNext/next)"));return!0}'
 'function __s31R(l,k,F,st){var r=__s31T[k];return __s31On(l,k,F,st)?{k:1,C:[r[0]],t:r[1]}:null}'
)
assert '//' not in FNS
E = []
def ed(nm, a, r):
    E.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
ed('S31-610a-fns', 'function __s29Sig(l,o){', FNS + 'function __s29Sig(l,o){')
ed('S31-610b-tag', 'T.push([f,1===rv.C.length?rv:{k:1,C:[X.name]},!1,X.name+"."+w+e.descriptor])',
   'T.push([f,1===rv.C.length?rv:{k:1,C:[X.name]},!1,X.name+"."+w+e.descriptor+(1===rv.C.length&&rv.t?"#"+rv.t:"")])')
ed('S31-610c-ret', 'F=T[i][0].fn;if(!F||!F.__isCompiled||!(md=F.__methodDef)||!md.code)return null;',
   'F=T[i][0].fn;if(F&&!F.__isCompiled&&T[i][3]&&void 0!==__s31T[T[i][3]]){w=__s31R(l,T[i][3],F,st);if(!w)return null;v=void 0===v?w:__s29U(v,w);if(!v)return null;continue}if(!F||!F.__isCompiled||!(md=F.__methodDef)||!md.code)return null;')
ed('S31-610d-key', '"C"+v.C.join(",")+";"', '"C"+v.C.join(",")+(v.t?"#"+v.t:"")+";"')
ed('S31-610e-nat', 'st.nat.add(t[3]||e.owner+"."+e.name+e.descriptor);return __s3NatOk(F,e.descriptor)}',
   'st.nat.add(t[3]&&void 0!==__s31P[__s31B(t[3])]?__s31On(l,t[3],F,st)?t[3]:"#off":t[3]||e.owner+"."+e.name+e.descriptor);return __s3NatOk(F,e.descriptor)}')
ed('S31-610f-wl', 'for(q of st.nat)if(1!==__s29N[q]){ok=!1;break}', 'for(q of st.nat)if(1!==__s29N[q]&&1!==__s31N[q]){ok=!1;break}')
ed('S31-610g-entry', 'E.push({G:q,ok:ok});', 'E.push({G:q,ok:ok,x:st.x?__s31X(l):0});')
ed('S31-610h-front', 'for(j=0;j<E.length;j++)if(__s29Gq(l,E[j].G,y,I,S))return', 'for(j=0;j<E.length;j++)if((0===E[j].x||E[j].x===__s31X(l))&&__s29Gq(l,E[j].G,y,I,S))return')
ed('S31-610i-scan', 'for(j=0;j<E.length;j++)if(__s29Gm(l,E[j].G,R))return', 'for(j=0;j<E.length;j++)if((0===E[j].x||E[j].x===__s31X(l))&&__s29Gm(l,E[j].G,R))return')
t2 = tr
for x in E:
    assert t2.count(x['anchor']) == 1, (x['id'], t2.count(x['anchor']))
    t2 = t2.replace(x['anchor'], x['replacement'], 1)
if MUT == 'flip':     # result mutation: a 600-bound compiled call that returns an int returns it ^ 1 (as S29/S30)
    a = 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{return l._callFound(n,y,I,desc)}'
    assert t2.count(a) == 1
    t2 = t2.replace(a, 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{var __r=l._callFound(n,y,I,desc);return md&&md.__s29c&&"I"===desc.charAt(desc.length-1)&&md.__s29c.E.some(function(q){return q.ok})&&"number"==typeof __r?__r^1:__r}', 1)
if MUT == 'anyrecv':  # rule mutation: a bound receiver's target is accepted without proving it (as S29/S30)
    a = 'for(var j=0;j<T.length&&ok;j++){a[0]=T[j][1];st.a=a;ok=__s29F(l,T[j],e,d,st)}'
    assert t2.count(a) == 1
    t2 = t2.replace(a, 'for(var j=0;j<T.length&&ok;j++){a[0]=T[j][1];st.a=a;ok=T[j][1]&&2===T[j][1].k?!0:__s29F(l,T[j],e,d,st)}', 1)
if MUT or REAL or os.environ.get('S31_IN'):
    p = os.path.join(S, 'scratch', os.environ.get('S31_OUT', 'translator-610') + ('-real' if REAL else '') + ('-mut-' + MUT if MUT else '') + '.js')
    open(p, 'w', encoding='utf-8').write(t2); print('written', p); sys.exit(0)
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
out = os.path.join(S, 'recipes', '610-S31-typed-native-returns.json')
json.dump(E, open(out, 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', 'translator-610.js'), 'w', encoding='utf-8').write(t2)
print('ok x1', [x['id'] for x in E], os.path.getsize(out), 'bytes', hashlib.sha256(open(out, 'rb').read()).hexdigest().upper())
