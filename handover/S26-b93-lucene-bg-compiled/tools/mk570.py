"""S26 recipe 570: widen b93-30's background compiled-leaf rule (S3: __s3Chk / __s3Targets) in two exact places.

Old rule (js_translator.js, b93-30): a call from an interpreted background frame runs the callee as compiled JS only if
__s3Chk proves the callee's whole closure can never wait. It refused
  (1) every invokedynamic, and
  (2) every invokevirtual/invokeinterface whose owner is a native class, unless the class is String or final.
Lucene's hot indexing methods hit exactly these: StringHelper.murmurhash3_x86_32 calls VarHandle.get([BI)I (native class
java/lang/invoke/VarHandle), StandardTokenizerImpl.zzRefill calls Reader.read([CII)I (native class java/io/Reader), and
ArrayUtil.oversize builds an error message with a string-concat invokedynamic.

570a  (__s26Nat, new) for a native CLASS (not an interface, not an engine class, not a stub/fallback), the possible
      targets are C's own native method plus the method each subclass resolves to, found through the same subclass
      index the defined-class branch already uses (__s3Idx: defined and native classes by their superName/interfaces).
      Each target then goes through the unchanged __s3Fn: a native target must not be __waits and may take only
      primitive/array/whitelisted arguments (__s3NatOk), a defined override must itself pass __s3Chk. Refused (null, old
      answer) when C is an interface (lambda and Proxy objects carry interface names), when any native class other than
      Object has no superName (then the index could miss a native subclass), on any stub/engine class in the subtree,
      or past 4096 classes.
570b  (__s26Cat, new) an invokedynamic passes only when its bootstrap is StringConcatFactory.makeConcatWithConstants or
      makeConcat with no constant arguments beyond the recipe (no \\u0002 markers), and every dynamic argument is
      I/J/Z/B/S/C or java/lang/String. Such a concat calls no Java code: no toString(), no class load.
Why the old path and the new path give the same answers: a native method called from an interpreted background frame
already runs with _bgNativeDepth=1 (Sa: `!0!==T.__waits&&(l._bgNativeDepth=1)`), and a compiled leaf runs inside
_callFound, which raises _bgNativeDepth by one; every native in js_translator/js_bridge tests only `0===_bgNativeDepth`
(37 sites), so a non-waiting native behaves the same at depth 1 or 2. A defined override is either proven by __s3Chk
or makes the whole callee interpreted as before. Nothing else changes: the slice, frame-share cap, loop checks, memo
versions (__s3V) and the interpreter itself are untouched.
Writes S26\\recipes\\570-S26-bg-leaf-native-class-cha.json; anchors asserted x1 against S26\\src\\base."""
import json, os, sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S26-b93-lucene-bg-compiled'
MUT = os.environ.get('MUT570', '')  # '' = the recipe; 'nosub' = mutation that ignores subclasses (must be caught)
tr = open(os.path.join(S, 'src', 'base', 'jvm_js_translator.js'), encoding='utf-8').read()
assert tr.count('__s26') == 0
LOG = ('globalThis.__s26l||(globalThis.__s26l=1,console.info("[S26] background compiled leaves: native-class calls are '
       'checked through their subclasses, string-concat invokedynamic is allowed"))')
SUBQ = '' if MUT == 'nosub' else 'var q=(x.sub.get(C.name)||[]).slice();'
NAT = ('function __s26Nat(l,C,name,desc,f){if(!f||!f.fn||f.fn.__isCompiled||!C.isNative||void 0!==C._eng||C.isInterface||C.isStub||C.fallbackOnly||"java/lang/Object"===C.name)return null;'
       'var N=l.nativeClasses,z=l.__s26n;if(!z||z.n!==N.size){var ok=!0;for(var K of N.values())if(K&&!K.isInterface&&!K.superName&&"java/lang/Object"!==K.name){ok=!1;break}z=l.__s26n={n:N.size,ok:ok}}if(!z.ok)return null;'
       'var x=__s3Idx(l),t=[f],seen=new Set([f]),got=new Set;' + (SUBQ or 'var q=[];') +
       'for(var k=0;k<q.length;k++){if(k>=4096)return null;var S=q[k];if(got.has(S))continue;got.add(S);if(S.isStub||S.fallbackOnly||void 0!==S._eng)return null;'
       'var g=l._lookupMethodHierarchy(S,name,desc,!0);g&&!seen.has(g)&&(seen.add(g),t.push(g));var u=x.sub.get(S.name);if(u)for(var j=0;j<u.length;j++)q.push(u[j])}'
       + LOG + ';return t}')
CAT = ('function __s26Cat(c,e){if(!e||void 0===e.bootstrapMethodAttrIndex||!c||!c.bootstrapMethods)return!1;var b=c.bootstrapMethods[e.bootstrapMethodAttrIndex],r=b&&b.methodRef;'
       'if(!r||"java/lang/invoke/StringConcatFactory"!==r.owner)return!1;var A=b.args||[];if("makeConcat"===r.name){if(0!==A.length)return!1}'
       'else{if("makeConcatWithConstants"!==r.name||1!==A.length||!A[0]||"string"!=typeof A[0].value||A[0].value.indexOf("\\u0002")>=0)return!1}'
       'var p=ih(e.descriptor).params;for(var i=0;i<p.length;i++){var q=p[i];if(!(1===q.length&&"IJZBSC".indexOf(q)>=0||"Ljava/lang/String;"===q))return!1}return!0}')
a0 = 'function __s3Safe(l,c,m){'
r0 = NAT + CAT + a0
a1 = ('if(C.isNative||void 0!==C._eng){var f=l._lookupMethodHierarchy(C,name,desc,!0);t=f&&("java/lang/String"===C.name||C.parsed&&16&C.parsed.accessFlags||16&(f.accessFlags|0))?[f]:null}')
r1 = ('if(C.isNative||void 0!==C._eng){var f=l._lookupMethodHierarchy(C,name,desc,!0);t=f&&("java/lang/String"===C.name||C.parsed&&16&C.parsed.accessFlags||16&(f.accessFlags|0))?[f]:__s26Nat(l,C,name,desc,f)/*S26a*/}')
a2 = 'var o=I[i],u=o.op,e;if(186===u){ok=!1;break}if(178===u||179===u||187===u){e=P[o.idx];var k=e&&l._resolveClassNoInit(178===u||179===u?e.owner:e.name);ok=!!k&&2===k.initState&&!k.isStub;continue}if(183===u||184===u){e=P[o.idx];if(!e||void 0!==e.strInit){ok=!1;break}var C=l._resolveClassNoInit(e.owner);if(!C||C.isStub||184===u&&2!==C.initState){ok=!1;break}var w=l.resolveMemberAlias(e.owner,e.name),f=184===u?l._lookupMethodHierarchy(C,w,e.descriptor,!1):"<init>"===w?l._getCompiledOrNativeMethod(C,"<init>",e.descriptor,null,null):l._lookupMethodHierarchy(C,w,e.descriptor,!0,null,null,!0);if(!f){ok=!1;break}ok=__s3Fn('
r2 = a2.replace('if(186===u){ok=!1;break}', 'if(186===u){if(!__s26Cat(c,P[o.idx])){ok=!1;break}continue/*S26b*/}', 1)
R = []
for a, r, nm in [(a0, r0, 'S26-570a-fns'), (a1, r1, 'S26-570b-native-class-targets'), (a2, r2, 'S26-570c-concat-indy')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
t2 = tr
for x in R:
    assert t2.count(x['anchor']) == 1, x['id']
    t2 = t2.replace(x['anchor'], x['replacement'], 1)
os.makedirs(os.path.join(S, 'scratch'), exist_ok=True)
if MUT:
    open(os.path.join(S, 'scratch', 'translator-570-mut-' + MUT + '.js'), 'w', encoding='utf-8').write(t2)
    print('mutation', MUT, 'written'); sys.exit(0)
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
out = os.path.join(S, 'recipes', '570-S26-bg-leaf-native-class-cha.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', 'translator-570.js'), 'w', encoding='utf-8').write(t2)
print('ok x1', [x['id'] for x in R], os.path.getsize(out), 'bytes')
