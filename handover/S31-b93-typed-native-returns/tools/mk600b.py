"""S30 (copy of S29 mk600.py): build recipe 600b (replaces 600) on b93-31 (src\\b31L);
S29: build recipe 600 (jvm:js_translator.js only, after 570 + 590) from tools\\s29.js.txt and apply it to the
b93-30 + 570 + 590 translator dumped from S28's lithium page (src\\s28L). Asserts every anchor x1.
env: MUT600 = '' | flip | anyrecv | nosig   (mutations, written to scratch only)   DBG600=1 keeps the debug recorder.
Output: recipes\\600-S29-native-interface-bound.json, scratch\\translator-600[-mut-X|-dbg].js"""
import json, os, re, sys, hashlib
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
MUT = os.environ.get('MUT600', ''); DBG = os.environ.get('DBG600', '') == '1'
BASE = os.environ.get('S30_BASE', 'b31L')   # s28L = b93-30 + 570 + 590 (diagnosis only)
tr = open(os.path.join(S, 'src', BASE, 'jvm_js_translator.js'), encoding='utf-8').read()
SCRATCH_ONLY = BASE != 'b31L' or os.environ.get('S30_JS', 's30.js.txt') != 's30.js.txt'   # variants never overwrite the recipe
src = open(os.path.join(S, 'tools', os.environ.get('S30_JS', 's30.js.txt')), encoding='utf-8').read()
FNS = ''.join(x.strip() for x in src.splitlines())
assert '//' not in FNS.replace('://', ''), 'no line comments allowed'
if not DBG:
    a, b = FNS.index('/*DBG*/'), FNS.index('/*GBD*/') + len('/*GBD*/')
    FNS = FNS[:a] + FNS[b:]
# the native whitelist (natives allowed in a proof that follows a field of a bound object), see HANDOVER section 3
WL = [x.strip() for x in open(os.path.join(S, 'tools', 'natives600.txt'), encoding='utf-8') if x.strip() and not x.startswith('#')]
FNS = FNS.replace('var __s29N={};', 'var __s29N={' + ','.join(json.dumps(k) + ':1' for k in WL) + '};', 1)
if MUT == 'nosig':   # rule mutation: a lambda / Proxy / own-function object is bound as if it were a plain object of its __cls
    a = 'if("object"!=typeof o||o.__proxyHandler||o.__samMethodMap||"string"!=typeof o.__cls)return"#bad";'
    assert FNS.count(a) == 1
    FNS = FNS.replace(a, 'if("object"!=typeof o||"string"!=typeof o.__cls)return"#bad";', 1).replace('r=!C||C.name!==o.__cls||C.isStub||C.isInterface||', 'r=!C||C.name!==o.__cls||C.isStub||', 1)
if MUT == 'anyrecv':  # rule mutation: a bound receiver's target is accepted without proving it
    a = 'for(var j=0;j<T.length&&ok;j++){a[0]=T[j][1];st.a=a;ok=__s29F(l,T[j],e,d,st)}'
    assert FNS.count(a) == 1
    FNS = FNS.replace(a, 'for(var j=0;j<T.length&&ok;j++){a[0]=T[j][1];st.a=a;ok=T[j][1]&&2===T[j][1].k?!0:__s29F(l,T[j],e,d,st)}', 1)
a0 = 'function __s3Run(l,n,y,I,desc,md){'
r0 = FNS + a0
a1 = '&&!__s28Ok(l,T,y)/*S28a*/){s.idx++;var Pa='
r1 = '&&!__s28Ok(l,T,y)&&!__s29Ok(l,T,y,I,S)/*S28a*//*S29a*/){s.idx++;var Pa='
a2 = '||l.__s28k===T.__methodDef&&!(l.__s28k=null))/*S28b*/?__s3Run('
r2 = '||l.__s28k===T.__methodDef&&!(l.__s28k=null)||l.__s29k===T.__methodDef&&!(l.__s29k=null))/*S28b*//*S29b*/?__s3Run('
R = []
for a, r, nm in [(a0, r0, 'S30-600b-a-fns'), (a1, r1, 'S30-600b-b-bound-root'), (a2, r2, 'S30-600b-c-bound-run')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
t2 = tr
for x in R:
    assert t2.count(x['anchor']) == 1, x['id']
    t2 = t2.replace(x['anchor'], x['replacement'], 1)
if MUT == 'flip':     # result mutation: a 600-bound compiled call that returns an int returns it ^ 1
    a = 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{return l._callFound(n,y,I,desc)}'
    assert t2.count(a) == 1
    t2 = t2.replace(a, 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{var __r=l._callFound(n,y,I,desc);return md&&md.__s29c&&"I"===desc.charAt(desc.length-1)&&md.__s29c.E.some(function(q){return q.ok})&&"number"==typeof __r?__r^1:__r}', 1)
os.makedirs(os.path.join(S, 'scratch'), exist_ok=True)
if MUT or DBG or SCRATCH_ONLY:
    p = os.path.join(S, 'scratch', os.environ.get('S30_OUT', 'translator-600b') + ('-mut-' + MUT if MUT else '') + ('-dbg' if DBG else '') + '.js')
    open(p, 'w', encoding='utf-8').write(t2); print('written', p); sys.exit(0)
out = os.path.join(S, 'recipes', '600b-S30-native-interface-bound-fast.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', os.environ.get('S30_OUT', 'translator-600b') + '.js'), 'w', encoding='utf-8').write(t2)
print('ok x1', [x['id'] for x in R], os.path.getsize(out), 'bytes', hashlib.sha256(open(out, 'rb').read()).hexdigest().upper())
