"""S28 recipe 590: run Lucene StandardTokenizerImpl.getNextToken() compiled from an interpreted background frame when a
receiver-bound proof holds. Applies after 570 (S26) on jvm:js_translator.js; does not touch js_bridge.js (580's file).

Rule (all in __s28Ok, called by Sa only after the unchanged __s3Safe said 'interpret'):
  root   the callee is exactly org/apache/lucene/analysis/standard/StandardTokenizerImpl.getNextToken()I, the class is
         final, has no field traps, the receiver y is a plain object of that class (no proxy, no lambda).
  bind   r = y.zzReader (read with the runtime's own getField). r is a plain object whose runtime class R is a defined,
         concrete, non-stub class (not native, not an engine class, no stub ancestor).
  proof  __s28W walks the whole call tree from getNextToken, at most depth 8 (as __s3Chk), with a STRICTER rule than
         __s3Chk, so it never relies on __s3Chk's answer and never writes __s3Chk's memo:
           - no invokedynamic, monitorenter/exit, jsr/ret, anewarray/multianewarray/checkcast/instanceof, and ldc only
             of int/float/long/double/String (no class, MethodHandle, MethodType or dynamic constant);
           - getstatic/putstatic/new only of initialised, non-stub classes (as __s3Chk); getfield/putfield only on
             defined classes without field traps; NO putfield of a field named zzReader anywhere in the tree;
           - every native reached must be one of 10 listed pure natives (__s28N) and not __waits; no other native,
             so no reflection, Unsafe, VarHandle, MethodHandle, or native that calls back into Java;
           - every compiled target must pass the same walk (virtual targets from the existing __s3Targets, which
             includes every loaded subclass and is re-checked whenever a class is defined: __s3V);
           - in a BOUND method (an instance method of StandardTokenizerImpl entered with receiver y, and that never
             stores to local 0), a virtual call whose receiver is proven to be `aload_0; getfield zzReader` dispatches
             to exactly R's method, and a call whose receiver is proven to be `aload_0` to a StandardTokenizerImpl
             method stays bound. The receiver is found by a backward stack walk over straight-line code with known
             stack effects and no jump target or handler start between producer and call.
  why exact  the compiled call has no switch point, so no other thread runs during it; nothing in the tree can write
         y.zzReader (no putfield zzReader, no reflective/native writer, no callback into unchecked Java); so the reader
         seen at every bound call site is r, whose class is R, and virtual dispatch on r resolves to R's method.
         Anything the proof does not cover returns false, and getNextToken is interpreted exactly as before.
Writes S28\\recipes\\590-S28-tokenizer-bound-reader.json; asserts each anchor x1 against S28\\src\\s26L (b93-30 + 570).
MUT590=nocheck writes scratch\\translator-590-mut-nocheck.js: the bound read target is accepted without checking it
(must be caught by the yielding-Reader test). MUT590=flip: the bound compiled call returns token type ^ 1."""
import json, os, sys
S = r'C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S28-b93-tokenizer-bound'
MUT = os.environ.get('MUT590', '')
tr = open(os.path.join(S, 'src', 's26L', 'jvm_js_translator.js'), encoding='utf-8').read()
assert tr.count('__s28') == 0 and tr.count('__s26Nat') >= 2

BCHK = '!0' if MUT == 'nocheck' else '__s28F(l,g,e,d,st,!1)'
FNS = (
 'var __s28B="org/apache/lucene/analysis/standard/StandardTokenizerImpl",__s28N={'
 '"java/lang/Character.codePointAt([CII)I":1,"java/lang/Character.charCount(I)I":1,"java/lang/Character.isHighSurrogate(C)Z":1,'
 '"java/lang/System.arraycopy(Ljava/lang/Object;ILjava/lang/Object;II)V":1,"java/lang/Math.min(II)I":1,'
 '"java/lang/String.getChars(II[CI)V":1,"java/lang/String.charAt(I)C":1,"java/lang/String.length()I":1,'
 '"java/io/IOException.<init>(Ljava/lang/String;)V":1,"java/lang/Error.<init>(Ljava/lang/String;)V":1};'
 # stack effect [pop,push] in JVM slots for the ops the receiver walk may cross; anything else stops the walk
 'function __s28E(o,P){var u=o.op,e;if(1<=u&&u<=8||11<=u&&u<=13||16<=u&&u<=19||21===u||23===u||25===u||26<=u&&u<=29||34<=u&&u<=37||42<=u&&u<=45)return[0,1];'
 'if(9===u||10===u||14===u||15===u||20===u||22===u||24===u||30<=u&&u<=33||38<=u&&u<=41)return[0,2];'
 'if(46===u||48===u||50<=u&&u<=53||96===u||98===u||100===u||102===u||104===u||106===u||108===u||110===u||112===u||114===u||120===u||122===u||124===u||126===u||128===u||130===u)return[2,1];'
 'if(47===u||49===u)return[2,2];if(116===u||118===u||145<=u&&u<=147||190===u||134===u)return[1,1];if(133===u||135===u)return[1,2];if(136===u)return[2,1];'
 'if(178===u||180===u){e=P[o.idx];if(!e||!e.descriptor)return null;var w="J"===e.descriptor||"D"===e.descriptor?2:1;return[178===u?0:1,w]}return null}'
 # index of the instruction that produces stack slot k (0 = top) just before I[i]; -1 if not provable
 'function __s28P(I,P,i,k,G){for(var j=i-1;j>=0;j--){if(G.has(I[j+1].pc))return-1;var f=__s28E(I[j],P);if(!f)return-1;if(k<f[1])return 1===f[1]&&0===k?j:-1;k=k-f[1]+f[0]}return-1}'
 'function __s28T(o){return 42===o.op||25===o.op&&0===o.idx}'
 # per call site: 1 = receiver is this, 2 = receiver is this.zzReader; null when local 0 is ever stored or jsr/ret is used
 'function __s28S(I,P,m){if(void 0!==m.__s28s)return m.__s28s;var G=new Set,i,j,o,u,q;'
 'for(i=0;i<I.length;i++){o=I[i];u=o.op;if(0===o.idx&&(54<=u&&u<=58||132===u)||59===u||63===u||67===u||71===u||75===u||168===u||169===u||201===u)return m.__s28s=null;'
 'void 0!==o.target&&G.add(o.target);void 0!==o.defTarget&&G.add(o.defTarget);if(q=o.targets){if("number"!=typeof q.length)return m.__s28s=null;for(j=0;j<q.length;j++)G.add(q[j])}'
 'if(q=o.pairs)for(j=0;j<q.length;j++)G.add(q[j][1])}var X=m.code.exceptionTable||[];for(i=0;i<X.length;i++){if("number"!=typeof X[i].handlerPc)return m.__s28s=null;G.add(X[i].handlerPc)}'
 'var r=new Int8Array(I.length);for(i=0;i<I.length;i++){o=I[i];u=o.op;if(182!==u&&183!==u&&185!==u)continue;var e=P[o.idx];if(!e)continue;var p=ih(e.descriptor).params,k=0;'
 'for(j=0;j<p.length;j++)k+="J"===p[j]||"D"===p[j]?2:1;var x=__s28P(I,P,i,k,G);if(x<0)continue;if(__s28T(I[x])){r[i]=1;continue}'
 'var g=I[x];if(180===g.op){var f=P[g.idx];if(f&&f.owner===__s28B&&"zzReader"===f.name&&"Ljava/io/Reader;"===f.descriptor){var y=__s28P(I,P,x,0,G);y>=0&&__s28T(I[y])&&(r[i]=2)}}}return m.__s28s=r}'
 'function __s28F(l,f,e,d,st,bd){var F=f&&f.fn;if(!F||F.__s3bad)return!1;if(F.__isCompiled)return!!F.__methodDef&&!!F.__methodDef.code&&__s28W(l,F.__clsObj,F.__methodDef,d+1,st,bd);'
 'return!bd&&!0!==F.__waits&&1===__s28N[e.owner+"."+e.name+e.descriptor]}'
 'function __s28W(l,c,m,d,st,bd){var K=st.memo.get(m),z=bd?1:0;if(K&&void 0!==K[z])return K[z];var stk=bd?st.sb:st.sn;if(stk.has(m))return!0;'
 'if(m.__s3bad||!m.code||!c||!c.cp||(m._weaves&&m._weaves.length)||8<d)return!1;if(bd&&(c.name!==__s28B||8&m.accessFlags))return!1;stk.add(m);var ok=!0;'
 'try{var I=Wt(m.code,c.cp).insns,P=c.cp,Z=bd?__s28S(I,P,m):null;if(bd&&!Z)ok=!1;'
 'for(var i=0;i<I.length&&ok;i++){var o=I[i],u=o.op,e,k,C,w,f;'
 'if(186===u||194===u||195===u||168===u||169===u||201===u||189===u||192===u||193===u||197===u){ok=!1;break}'
 'if(18<=u&&u<=20){e=P[o.idx];ok=!!e&&(3===e.tag||4===e.tag||5===e.tag||6===e.tag||8===e.tag);continue}'
 'if(178===u||179===u||187===u){e=P[o.idx];k=e&&l._resolveClassNoInit(178===u||179===u?e.owner:e.name);ok=!!k&&2===k.initState&&!k.isStub;continue}'
 'if(180===u||181===u){e=P[o.idx];if(!e||181===u&&"zzReader"===e.name){ok=!1;break}k=l._resolveClassNoInit(e.owner);ok=!!k&&!k.isNative&&!k.isStub&&void 0===k._eng&&!(l._hasFieldTraps(k)&&(l._findNativeFieldDef(k,e.name)||l._findNativeFieldDef(k,l.resolveMemberAliasInHierarchy(e.owner,e.name,e.descriptor))));continue}'
 'if(183===u||184===u){e=P[o.idx];if(!e||void 0!==e.strInit){ok=!1;break}C=l._resolveClassNoInit(e.owner);if(!C||C.isStub||184===u&&2!==C.initState){ok=!1;break}'
 'w=l.resolveMemberAlias(e.owner,e.name);f=184===u?l._lookupMethodHierarchy(C,w,e.descriptor,!1):"<init>"===w?l._getCompiledOrNativeMethod(C,"<init>",e.descriptor,null,null):l._lookupMethodHierarchy(C,w,e.descriptor,!0,null,null,!0);'
 'if(!f){ok=!1;break}ok=__s28F(l,f,e,d,st,183===u&&bd&&1===Z[i]&&e.owner===__s28B&&!!f.fn&&!!f.fn.__clsObj&&f.fn.__clsObj.name===__s28B);continue}'
 'if(182===u||185===u){e=P[o.idx];if(!e){ok=!1;break}w=l.resolveMemberAlias(e.owner,e.name);'
 'if(bd&&2===Z[i]){var g=l._lookupMethodHierarchy(st.R,w,e.descriptor,!0);ok=!!g&&' + BCHK + ';continue}'
 'var T=__s3Targets(l,e.owner,w,e.descriptor);if(!T){ok=!1;break}var sb=bd&&1===Z[i]&&e.owner===__s28B;'
 'for(var j=0;j<T.length&&ok;j++)ok=__s28F(l,T[j],e,d,st,sb&&!!T[j].fn&&!!T[j].fn.__clsObj&&T[j].fn.__clsObj.name===__s28B)}}}catch(x){ok=!1}'
 'stk.delete(m);K||st.memo.set(m,K=[void 0,void 0]);K[z]=ok;return ok}'
 'function __s28Ok(l,T,y){l.__s28k=null;var md=T.__methodDef,c=T.__clsObj;if(!md||"getNextToken"!==md.name||"()I"!==md.descriptor||!c||c.name!==__s28B)return!1;'
 'try{if(null==y||"object"!=typeof y||y.__proxyHandler||y.__samMethodMap||l._getClassName(y)!==__s28B||!c.parsed||!(16&c.parsed.accessFlags)||l._hasFieldTraps(c))return!1;'
 'var r=l.getField(y,__s28B,"zzReader","Ljava/io/Reader;");if(null==r||"object"!=typeof r||r.__proxyHandler||r.__samMethodMap)return!1;'
 'var R=l._resolveClassNoInit(l._getClassName(r));if(!R||R.isNative||R.isStub||R.isInterface||void 0!==R._eng||R.parsed&&1024&R.parsed.accessFlags||l._hasStubAncestor(R))return!1;'
 'var v=__s3V(l),h=md.__s28c;if(!h||h.v!==v||h.R!==R){h=md.__s28c={v:v,R:R,ok:__s28W(l,c,md,0,{R:R,memo:new Map,sb:new Set,sn:new Set},!0)};'
 'h.ok&&(globalThis.__s28l||(globalThis.__s28l=1,console.info("[S28] background compiled getNextToken: StandardTokenizerImpl.zzReader is bound to its runtime class "+R.name)))}'
 'return!!h.ok&&(l.__s28k=md,!0)}catch(x){return!1}}')
a0 = 'function __s3Run(l,n,y,I,desc,md){'
r0 = FNS + a0
a1 = 't.frames.length<96&&!__s3Safe(l,T.__clsObj,T.__methodDef)){s.idx++;var Pa='
r1 = 't.frames.length<96&&!__s3Safe(l,T.__clsObj,T.__methodDef)&&!__s28Ok(l,T,y)/*S28a*/){s.idx++;var Pa='
a2 = 'var Ua=T.__isCompiled?(T.__methodDef&&!0===T.__methodDef.__s3r&&T.__methodDef.__s3v===__s3V(l)?__s3Run('
r2 = 'var Ua=T.__isCompiled?(T.__methodDef&&(!0===T.__methodDef.__s3r&&T.__methodDef.__s3v===__s3V(l)||l.__s28k===T.__methodDef&&!(l.__s28k=null))/*S28b*/?__s3Run('
R = []
for a, r, nm in [(a0, r0, 'S28-590a-fns'), (a1, r1, 'S28-590b-bound-root'), (a2, r2, 'S28-590c-bound-run')]:
    assert tr.count(a) == 1, (nm, tr.count(a))
    R.append(dict(id=nm, target='jvm:js_translator.js', anchor=a, replacement=r))
t2 = tr
for x in R:
    assert t2.count(x['anchor']) == 1, x['id']
    t2 = t2.replace(x['anchor'], x['replacement'], 1)
if MUT == 'flip':
    a = 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{return l._callFound(n,y,I,desc)}'
    assert t2.count(a) == 1
    t2 = t2.replace(a, 'function __s3Run(l,n,y,I,desc,md){l.__s3in=1+(0|l.__s3in);try{var __r=l._callFound(n,y,I,desc);return md&&"getNextToken"===md.name&&md.__s28c&&md.__s28c.ok&&__r>=0?__r^1:__r}', 1)
os.makedirs(os.path.join(S, 'scratch'), exist_ok=True)
if MUT:
    open(os.path.join(S, 'scratch', 'translator-590-mut-' + MUT + '.js'), 'w', encoding='utf-8').write(t2)
    print('mutation', MUT, 'written'); sys.exit(0)
os.makedirs(os.path.join(S, 'recipes'), exist_ok=True)
out = os.path.join(S, 'recipes', '590-S28-tokenizer-bound-reader.json')
json.dump(R, open(out, 'w', encoding='utf-8'), indent=1)
open(os.path.join(S, 'scratch', 'translator-590.js'), 'w', encoding='utf-8').write(t2)
print('ok x1', [x['id'] for x in R], os.path.getsize(out), 'bytes')
