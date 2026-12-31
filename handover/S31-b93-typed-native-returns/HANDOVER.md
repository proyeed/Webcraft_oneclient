# S31: typed native returns after 600b (recipe 610), item it_72cab5b3

Worker: kirocrew-worker, 2026-12-28, 10:10 AM to about 12:20 PM PST. `S31` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S31-b93-typed-native-returns`, `S30` = `...\handover\S30-b93-600-walltime`, `S29` = `...\handover\S29-b93-native-interfaces`, `B31` = `...\handover\B31-b93-31-build`.
JJ was online, so **no test Chrome or browser of any kind was started** and InitTest was not run. Everything ran offline: KiroCrew's Node (`KiroCrew.exe`, `ELECTRON_RUN_AS_NODE=1`), Python, javap, the build's own syntax check. All files were written in `S31`; S26, S29, S30 and B31 were only read. Nothing went to the Desktop. `js_bridge.js` is untouched. No mod work is skipped, delayed, stubbed or switched off; the slice, frame-share cap, loop checks, interpreter, `__s3Chk`, 590 and 600b's proof are unchanged.

## 1. Short answer

- **No exact typed-return rule that saves work exists for this target inside the budget. Do not ship 610.** The recipe is built and correct, but on the real runtime it switches itself off, so it saves nothing (section 3).
- **The brief's premise is half right.** `LinkedHashMap.values()` -> `ArrayList` -> `Iterator` is how the natives in `js_bridge.js` look right after `B.install`. **As soon as the jars load, the runtime replaces those natives with the translator's own `java/util` collection engine** (the `_jk` hash tables in `jvm:js_translator.js`). From then on, `values()` returns a cached `java/util/LinkedHashMap$LinkedValues` view, its `iterator()` returns `java/util/LinkedHashMap$LinkedValueIterator`, and `next()` calls `Ft(e)`, the table rebuild. `Ft` can call `hashCode()` on the keys, and for a Java key that is a call back into Java (section 4). The pins for the bridge bodies therefore never match at proof time. 610 logs `[S31] pinned native body changed, typed return off: java/util/LinkedHashMap.values()Ljava/util/Collection;` once and leaves 600b's answers unchanged.
- **Even the real bodies would save little.** A diagnosis-only variant (`translator-610-real.js`) pins the post-load bodies **without** proving `Ft`/`da`/`Pt`/`Qe`. It compiles `getCurrentState` 113,472 times per run, but interpreted ops fall only from **58,410,626 to 57,389,378 (-1.75%)**. The reason: `getCurrentState` usually returns at once from `currentState[0]`, and its callers stay interpreted for other reasons (section 5).
- **Exactness of what was built** (S26/S29/S30 harness, real b93-31 + 600b translator and b93-31 bridge, 2,315 real mod-text docs): 610 vs 600b are byte-equal in bg m0 and m6, with the same ops, compiled calls, yields (1,350 in m6) and 0 `[S3-leaf]` violations. 600b's m0 output equals S26's PC JVM reference. The real variant is also byte-equal. The mutations are caught: **pin** (one space added to the pinned `values()` text) switches the rule off (ops 57,389,378 -> 58,410,626, log once). **flip** changes 2,316 lines. **anyrecv** drops yields from 1,350 to 0.
- **Builds:** both pages build: lithium and plain are each 319 ok / 0 FAIL / 1 skip (S30: 310/0/1). Syntax is ok. **Wall time** over 8 alternating rounds: 600b median 6,504 ms, 610 median 6,513 ms (+0.1%, inside the noise). Against S30's logs, the only new lines are the nine `S31-610*` lines, each `exact x1`.
- **Next target** (section 5): make the translator's own collection natives provable. That means a pinned audit of `Ft`, `ma`/`ga`, `Da`, `Oa`, `Fa`, `da`, `Pt` and `Qe` in `js_translator.js`, plus a per-call guard that the map's table is clean (the `Ft` no-op condition). Then allow abstract-method traps in the native whitelist, add `Tokenizer.correctOffset` with a bound `input`, and handle `Object.clone`. The roots are listed in section 5 with the refusal reasons.

## 2. Recipe 610 (built, not recommended for shipping)

`S31\recipes\610-S31-typed-native-returns.json`, **sha256 `0179F1FCFAF4E5418BCF30A4E286B7D77F7C5DA08396A91E4DEED113E0E0A409`**, 4,680 bytes, 9 entries, all in `jvm:js_translator.js`, applied after 600b (anchors are in 600b's text). Generator: `S31\tools\mk610.py`. Pins: `S31\tools\pins610.json`, written by `tools\pins.js` from the installed functions.

| id | change |
|---|---|
| `S31-610a-fns` | adds `__s31P` (pins), `__s31T` (typed returns), `__s31N` (whitelist), `__s31B`, `__s31X`, `__s31Mx`, `__s31On`, `__s31R` before `__s29Sig` |
| `S31-610b-tag` | `__s29Tg`: the dispatch key of a single-class receiver gets `#tag` when the value carries a 610 tag |
| `S31-610c-ret` | `__s29Rv`: a native target whose key is in `__s31T` returns the typed value `{k:1,C:[class],t:tag}` when `__s31On` passes; otherwise unknown, as before |
| `S31-610d-key` | `__s29K`: the memo key includes the tag (a tagged and an untagged value of the same class never share a proof) |
| `S31-610e-nat` | `__s29F`: a native whose base key is pinned is recorded under its key only when `__s31On` passes, else as `#off` (never whitelisted) |
| `S31-610f-wl` | `__s29Ok1`: whitelist test is `__s29N` or `__s31N` |
| `S31-610g-entry` | cache entries get `x` = environment stamp when a 610 rule was consulted, else 0 (one shape for all entries) |
| `S31-610h-front`, `S31-610i-scan` | 600b's front and 600's scan use an entry only when `x` is 0 or equals the current stamp |

Rule table (bridge bodies, as read after `B.install`):

| key | result | pinned text | why exact (as read) |
|---|---|---|---|
| `java/util/LinkedHashMap.values()Ljava/util/Collection;` | `java/util/ArrayList`, tag `v` | `function(){for(var e=Nr(this),t=[],r=0;r<e.length;r++)t.push(sp(e[r]));return _(t)}` | `Nr` reads `_entries`. It calls Java (`ir` -> `invokeInterface entrySet`) only when `xr(e)`, which is a defined-class receiver, and the receiver here is an exact native `LinkedHashMap`. `sp` reads entries. `_(t)` = `f("java/util/ArrayList",{_arr:t,_items:t})`. `f` uses `aliases[name]` and runs mixin field initialisers only when `_hasMixinFieldInits` and the class chain has any |
| `java/util/ArrayList.iterator()Ljava/util/Iterator;#v` | `java/util/Iterator`, tag `i` | `function(){return U(this.__cls===$m+"ArrayList"&&this._arr?this._arr:o(this))}` | a `v` value has `__cls` ArrayList and an array `_arr`, so `U(this._arr)` makes a plain `java/util/Iterator` with `_arr`/`_idx` (or the same through `f`) |
| `java/util/Iterator.hasNext()Z#i` | (int) | the bridge's boolean wrapper around `function(){return(0|this._idx)<r(this).length}` | reads `_idx` and `_arr` only |
| `java/util/Iterator.next()Ljava/lang/Object;#i` | unknown | `next(){return r(this)[this._idx++]}` | reads `_arr`, writes the iterator's own `_idx` (not a Java field) |

Live checks (`__s31On`, at every proof): the installed function's `Function.prototype.toString` must equal the pin, else the rule is off for that key, with one `console.warn` per key. `rt.__bridgeCtx` (the bridge's registry, which I confirmed is the `Wt`/`A` closure object through V8's inspector) must have no alias for `java/util/ArrayList` or `java/util/Iterator`. If `_hasMixinFieldInits` is set, both class chains must have no initialisers: the chain cache must be `null`, or the same walk over `nativeClasses` that `f` does must find none. The stamp `__s31X` = `1 + globalThis.__wcMxInitVer` (the bridge bumps that on every new mixin field initialiser), or -1 under an alias, so cached answers are not reused after such a change. Tags keep the rules to values made by the pinned natives. Untagged ArrayList/Iterator keys are never whitelisted. Lambda, Proxy and non-plain JS objects are still never bound (600's `__s29Sig` is unchanged; typed values are not bound objects and carry no guards).

*shortcut:* the pins are checked when a proof is made, not on every cached hit. A native swapped later without a class-count change (`__s3V`) would not be seen. Upgrade if the runtime ever swaps natives after start. Helper bodies (`Nr`, `sp`, `_`, `f`, `U`, `o`, `r`) cannot be read from the translator, so only the outer texts are pinned. Their texts as read are in `S31\logs\scopes-1.txt`.

## 3. Why it is off in the real runtime (the finding)

`tools\views.js` (`logs\views.txt`): before `loadJar`, `LinkedHashMap.values()` is the bridge body above. After loading the two Lucene jars:

```
values()   "values()Ljava/util/Collection;"(){let e=this._jvv;return!S(e)&&e._m===this||(e=Da(this,1),this._jvv=e),e}
view cls   java/util/LinkedHashMap$LinkedValues       iterator(): "iterator()Ljava/util/Iterator;"(){return Fa(this._m,this._mode)}
iter cls   java/util/LinkedHashMap$LinkedValueIterator
hasNext()  "hasNext()Z"(){return this._n!==b?1:0}
next()     "next()Ljava/lang/Object;"(){var e=this._m;if(e._mc!==this._x)throw u();var t=this._n;if(t===b)throw K();return Ft(e),this._n=da(e,this._g,this._i,t)?Pt(e,k,N+1):Pt(e,this._g,this._i),this._g=k,this._i=N,this._cur=t,Qe(e,t,this._mode)}
get()      ..."get(Ljava/lang/Object;)Ljava/lang/Object;"(e){var t=this._idMap;return ... vt.mapFindEntry(this,e) ...}
getClass() function(){return this&&this.__lambdaSite?Zu._getLambdaClassObject(this.__lambdaSite):e?e.call(this):Qu(Zu._getClassName(this))}
```

These are in `jvm:js_translator.js`, not the bridge. The game loads jars before any SmartSearch work, so the pinned bridge bodies are never the ones called on a background thread. 610's self-check sees this and stays off. That is the intended fallback, and offline it costs nothing measurable (section 6).

Why I did not simply pin the post-load bodies: `Da(e,t)` calls `Ft(e)` first. `Ft` rebuilds the table (`ma`/`ga`) whenever `_ja!==_entries`, `_jd` is set or the sizes differ. The rebuild hashes keys with `ce`, which for a Java object (`!$(e)`, proxy or lambda) calls `o(e,"hashCode","()I")`, a call into Java. `next()` calls `Ft` again on every element, then `da`, `Pt` and `Qe`, none of which I had time to read. `Oa(a,Xe)` calls `gt.newInstance(a)` for the view class. For `attributeImpls` the keys are `Class` objects, but the proof does not know a map's contents, so an exact rule needs a per-call guard on the map's table state as well (section 5). That did not fit in this item with the full proof standard.

## 4. Numbers (`S31\logs\offline-610.txt`, outputs `S31\scratch\q-*.txt`)

Harness `S31\tools\h600.js` (S30's copy, bridge from `S31\src\b31L` = B31's dump), probe `S31\scratch\s29probe.jar`, docs `S26\scratch\docs.txt`. `cmp` = `S26\tools\cmp.py`.

| run | translator | ops | compiled via 600/610 | yields | `[S3-leaf]` | output |
|---|---|---|---|---|---|---|
| bg m0, 2,315 docs | 600b (`scratch\translator-600b.js`, sha256 `8D7A57E5...`, = S30's) | 58,410,626 | 54,234 | 0 | 0 | reference; = S26 `ref-jvm.txt` byte-equal |
| bg m0 | **610** (`scratch\translator-610.js`) | **58,410,626** | 54,234 | 0 | 0 | **byte-equal** (0 diff lines); `[S31] pinned native body changed` x1 |
| bg m0 | 610-real (diagnosis, unproven) | **57,389,378 (-1.75%)** | 167,706 (`getCurrentState` 113,472) | 0 | 0 | byte-equal |
| bg m0 | 610-real + **pin** mutation | 58,410,626 | 54,234 | 0 | 0 | byte-equal; rule off, warn x1: **caught** |
| bg m0 | 610-real + **flip** | 57,389,471 | 167,706 | 0 | 0 | **2,316 lines differ: caught** |
| bg m6, 1,100 docs | 600b | 846,742 | 1,000 | **1,350** | 0 | reference |
| bg m6 | 610 | 846,742 | 1,000 | **1,350** | 0 | byte-equal |
| bg m6 | 610-real | 846,742 | 1,000 | 1,350 | 0 | byte-equal |
| bg m6 | 610-real + **anyrecv** | 261,938 | 1,300 | **0** | 0 | text equal, **switch points lost: caught** |

Not run for 610, because the recipe is off on this runtime and its answers are 600b's by construction: m1/m3/m5 and the main-thread runs. S30's table for 600b covers them, and 610 is identical to 600b whenever `__s31On` returns false, as it does at every proof here.

Wall time (Node, bg m0, `S30_LEAN=1`, 600b vs 610 alternating): see section 6.

## 5. Remaining roots and next target

Refusal reasons (`tools\why.js` on `tr-610-dbg2[-real].js`, 30 docs, logs `logs\why-610.txt`, `logs\why-610-real.txt`, summary `python tools\whysum.py <log>`):

| root | with 610 (shipped pins) | with the real bodies pinned (diagnosis) |
|---|---|---|
| `AttributeSource.getCurrentState` | `Collection.iterator` @46 (unknown, pin off) | **compiled** |
| `AttributeSource.clearAttributes`, `endAttributes`, `TokenStream.end` | as above | walk passes, but the whitelist step fails: the CHA targets of `AttributeImpl.clear()` include the abstract method's trap function (a non-compiled JS fn), which is not on the field-path whitelist |
| `StandardTokenizer.incrementToken`, `WordDelimiterGraphFilter.incrementToken` | getCurrentState | `Tokenizer.correctOffset` -> `CharFilter.correctOffset` on `input` (a Reader field, unknown) |
| `AttributeSource.captureState`, `State.clone`, `AttributeImpl.clone` | `Object.clone()` (op 191 at @22) | same |
| `AttributeSource.restoreState` (-> `ASCIIFoldingFilter`, `EnglishPossessiveFilter`, `EnglishMinimalStemFilter.incrementToken`) | `Object.getClass()` @13 on a reassigned local | same; then `LinkedHashMap.get(Class)` = `vt.mapFindEntry`, translator engine |
| `FlattenGraphFilter.releaseBufferedToken` / `incrementToken`, `LowerCaseFilter.incrementToken` | `Iterator.hasNext` @63 (slot holds hppc iterator and `InputNode`) | same |
| `RollingBuffer.freeBefore`, `FlattenGraphFilter.reset` | `List.clear` on `InputNode.tokens` | same |
| `FlattenGraphFilter.freeBefore` | `IntStream.min()` | same |

**Next target (one item): typed returns for the translator's own collection engine**, i.e. 610 with these pins:
1. Read and pin (in `js_translator.js`, so the recipe can check them by text) `Da`, `Ft`, `ma`, `ga`, `Oa`, `Fa`, `da`, `Pt`, `Qe`, `ce` and the `LinkedValues`/`LinkedValueIterator` natives. They are in the translator, so unlike the bridge helpers they can be pinned exactly.
2. Add a per-call guard that the map's table is clean, the condition under which `Ft` does nothing: `_js==null ? (_ja===_entries && _entries!=null && (0===_jk ? _entries.length<=Ce : _jh.length===_entries.length)) : (_jy===null || !_jd && _jy.length===_jn)`. Without it, `Ft` may hash Java keys.
3. In the same item, allow abstract-method trap functions (`__abstractMethodTrap`, which only throw) in the field-path whitelist. Without that, `clearAttributes` stays interpreted even with step 1.
The measured ceiling of step 1 alone is -1.75% ops. With step 3, `clearAttributes`/`endAttributes` should follow, but this was not measured. A larger cut needs `Tokenizer.correctOffset` (bind `input`'s class through the `Tokenizer.input` field, which is a Reader of a defined class in SmartSearch) and `Object.clone()` as a typed native (the result has the receiver's class).

## 6. Builds and wall time

Line: S30's line (B31's b93-31 + `S30\recipes` = 600b) + `S31\recipes` (`S31\tools\build.ps1 -kind lithium|plain`).

| | lithium | plain |
|---|---|---|
| file | `S31\build\webcraft-v31-preview-b93-31-s31-lithium.html` | `S31\build\webcraft-v31-preview-b93-31-s31.html` |
| bytes | 134,740,339 | 134,740,343 |
| sha256 | `E3E7A86DAAA37920BCFE309CAE88864EE1B30E9712349893637A8CC69FF24DCF` | `16A228D46FB21D495E2EFD65C8B4005804480E2E40E3CD2024BB1983075713E2` |
| ok / FAIL / skip | 319 / 0 / 1 (S30: 310 / 0 / 1; skip `S1-023-remap-scan-indexof` as before) | 319 / 0 / 1 |
| syntax | `syntax check: ok 11 scripts` | same |
| time | 63 s | 72 s |

`python tools\cmplog.py` against S30's logs, both pages: the only new lines are `ok S31-610a-fns` ... `S31-610i-scan  jvm:js_translator.js  exact x1 renamed {}`, and nothing is missing. These pages are evidence that the anchors apply. They are not for JJ, because 610 should not ship.

**Wall time** (`tools\tim.ps1 -tag fin -rounds 8`, Node, bg m0, 2,315 docs, `S30_LEAN=1`, 600b and 610 alternating in one session, raw data in `S31\logs\tim-fin.txt`, summary from `python tools\timsum.py fin`). The PC was otherwise idle apart from JJ's own use: no other S31 job ran, and both builds had finished first.

| translator | median | min-max | mean | ops | output sha |
|---|---|---|---|---|---|
| 600b | **6,504 ms** | 6,229-7,309 | 6,578 | 58,410,626 | `c47de664...` |
| 610 | **6,513 ms (+0.1%)** | 6,295-7,029 | 6,572 | 58,410,626 | same |

So 610 is not slower than b93-31 + 600b: the difference is +0.1% (mean -0.1%), well inside the 5-15% run-to-run noise S30 measured. It is not faster either, since it is off.

## 7. Browser runs still to do (when tests may resume)

None for 610, because it should not ship. Before the next target ships, its pages need S30's list: a cold start on Lithium and plain with DevTools closed (`nocdp.py`, 240 s, 141 jars), paired with b93-31 + 600b under the same PC load; then a warm start (`Added 0 and updated 0`); then F5, Settings and a 5-minute server join. In those runs, check that `[S31]` lines appear and how many times (on the real runtime this recipe would print the pin warning once per realm).

## 8. How to reproduce

```
cd S31   (ELECTRON_RUN_AS_NODE=1; KiroCrew.exe = C:\Program Files\KiroCrew\KiroCrew.exe)
KiroCrew.exe tools\pins.js src\b31L\jvm_js_translator.js            (bridge pins -> tools\pins610.json; S31_REAL=1 -> post-load pins610-real.json)
python tools\mk610.py                                               (recipe 610 + scratch\translator-610.js, every anchor x1)
$env:S31_REAL='1'; python tools\mk610.py; foreach ($m in 'pin','flip','anyrecv') { $env:MUT610=$m; python tools\mk610.py }; $env:MUT610=''; $env:S31_REAL=''
KiroCrew.exe tools\h600.js <translator> bg ..\S26-b93-lucene-bg-compiled\scratch\docs.txt <out> <mode 0|6> [max]   (S29_SRC=b31L, S29_PROBE=S31\scratch\s29probe.jar, S29_PCLS=S29Probe)
python ..\S26-b93-lucene-bg-compiled\tools\cmp.py <a> <b>
KiroCrew.exe tools\views.js scratch\translator-600b.js              (which natives run before/after jar load)
KiroCrew.exe tools\scopes.js <translator> <depth> "Class.method(desc)"   (closure helpers through V8 inspector; S31_JARS=1 loads the jars first)
$env:DBG600='1'; python tools\mk600b.py; $env:DBG600=''; $env:S31_IN='translator-600b-dbg.js'; $env:S31_OUT='tr-610-dbg'; python tools\mk610.py; python tools\mkdbg.py scratch\tr-610-dbg.js scratch\tr-610-dbg2.js; KiroCrew.exe tools\why.js scratch\tr-610-dbg2.js 30 '"S29'; python tools\whysum.py <log>
powershell -File tools\tim.ps1 -tag fin -rounds 8 -trlist 'scratch\translator-600b.js,scratch\translator-610.js'; python tools\timsum.py fin
powershell -File tools\build.ps1 -kind lithium|plain ; python tools\cmplog.py logs\build-<kind>.log ..\S30-b93-600-walltime\logs\build-<kind>.log
```

Not checked: m1/m3/m5 and main-thread runs for 610 (it is off, see section 4); any browser run; the bodies of `Ft`'s helpers and `da`/`Pt`/`Qe`. Risk: none from shipping 610, because it is off, but it also gains nothing, so the recommendation is to hold it and do the next target instead.
