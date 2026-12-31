# S29: native-interface calls on background threads through bound receivers (recipe 600), item it_2b938edd

Worker: kirocrew-worker, 2026-12-28 from 8:30 AM PST to about 9:10 AM PST. `S29` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S29-b93-native-interfaces`, `S28` = `...\handover\S28-b93-tokenizer-bound`, `S26` = `...\handover\S26-b93-lucene-bg-compiled`.
JJ was online, so **no test Chrome or browser of any kind was started**. Everything ran offline: KiroCrew's Node (`KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`), `java`/`javac`/`javap`, Python, and the build's own syntax check. All files were written in `S29`. S26, S27 and S28 were only read. Nothing was written to the Desktop. InitTest was not run. `js_bridge.js` is not touched (S27/580 owns it). No mod work is skipped, delayed, stubbed or switched off. The slice, the frame-share cap, the loop checks, the interpreter, `__s3Chk` and 590 are unchanged.

## 1. Short answer

- **Recipe 600**: `S29\recipes\600-S29-native-interface-bound.json`, **sha256 `EC79F07DCD72E6ABE69608DB2316372DBB70BC1713A6693A5BF1C4206F70AEA5`**, 11,019 bytes, 3 entries, all in `jvm:js_translator.js`, applied after 570 and 590. Generator: `S29\tools\mk600.py`; JS source: `S29\tools\s29.js.txt`; native list: `S29\tools\natives600.txt`.
- **What it does.** When the interpreter is about to push an interpreted frame for a `org/apache/lucene/*` method that S3 and 590 refused, 600 tries its own proof. The proof works on the **actual objects** the call is made with: the receiver and the arguments, the objects reached from them through fields, and objects created by `new` inside the call tree. For those values the possible class is known exactly, so a call through a native interface (`CharSequence.charAt/length`, `Map.isEmpty`, `Iterator.hasNext`, ...) has exactly one target. Every target is then proven the same way as S3 does (no waiting native, no monitor, classes initialised, ...). The proof result is cached under guards (the class of each value it used) and the S3 class version. **Lambda objects, Proxy objects and JS objects that are not a plain instance of a concrete class are never bound**, so any call that reaches one stays interpreted exactly as before.
- **Offline result** (S26/S28 harness, real b93-30 + 570 + 590 translator and bridge, SmartSearch's analyzer chain, the 2,315 real mod-text documents): old background, new background, old main and new main are **byte-equal (2,172,864 bytes, 0 differing lines)**. **Interpreted background ops: 70,582,958 -> 58,410,626 (-17.2%)**. 54,234 calls per run now go compiled through 600. Yields, `[S3-leaf]` violations and exception class/message/trace are identical old vs new in every mode, including a lambda CharSequence, a Proxy CharSequence and JS objects with their own function properties as receivers.
- **Mutation checks caught both kinds**: result mutation (a 600-bound int result ^ 1) gives **2,316 differing lines**. Rule mutation `anyrecv` (a bound receiver's target accepted without proof) lets the sleeping `SlowCS.charAt` run compiled: **yields 1,350 -> 0**.
- **Builds:** both pages built: 280 ok, 0 FAIL, 1 skip. Syntax check ok. Compared with S28's build logs, the only new lines are the three `S29-600*` lines.
- **What it does not do (the honest part).** The filter chain's `incrementToken` methods, `FlattenGraphFilter.releaseBufferedToken` and the `AttributeSource` state copies (`clearAttributes`, `captureState`, `restoreState`) **still run interpreted**. I found no exact proof for them inside this approach. Their native-interface receivers are not the call's own objects: they are objects returned by native code (`LinkedHashMap.values().iterator()` in `getCurrentState`), or Java collections held in fields of objects that come out of arrays (`RollingBuffer` -> `InputNode.tokens` / `List.clear`), or `Object.getClass()` / `Object.clone()` results. Section 6 gives the numbers and the next target. The cut that did land is `BytesRef(CharSequence)` / `UnicodeUtil.UTF16toUTF8(CharSequence)`, the hppc iterators built with `new`, `AttributeSource.hasAttributes`, and filter/tokenizer constructors.
- **Risk to check in the browser:** in Node the new background run takes **about 12% more wall time** (3 alternating pairs: 7,553/7,231/6,917 ms old vs 8,275/8,702/8,019 ms new), even though interpreted ops drop by 17%. A Node profile shows no single hot spot (section 4). Node's interpreter loop is JIT-compiled and cheap per op, while the browser's 1 ms slices are bounded by op count and the frame-share cap, so the browser result may differ. **But this must be measured before 600 ships** (section 7, run 1).

## 2. What runs where now (sampled top background frame, 200 docs, `S26_SAMPLE=1`)

| top frame at slice end | b93-30 + 570 + 590 | + 600 |
|---|---|---|
| `FlattenGraphFilter.releaseBufferedToken` | 100 | 123 |
| `UnicodeUtil.UTF16toUTF8` (CharSequence) | 72 | **0** (compiled inside `BytesRef.<init>`) |
| `FlattenGraphFilter.incrementToken` | 66 | 69 |
| `ASCIIFoldingFilter.incrementToken` | 36 | 39 |
| `RollingBuffer.freeBefore` | 33 | 40 |
| `StandardTokenizer.incrementToken` | 23 | 40 |
| `WordDelimiterGraphFilter.incrementToken` | 24 | 29 |
| `AttributeSource.restoreState` | 21 | 25 |
| interpreted ops (200 docs) | 5,352,784 | **4,403,621 (-17.7%)** |

The output is byte-equal (`scratch\s-jvm_js_translator.js-200.txt` = `scratch\s-translator-600.js-200.txt`). The remaining frames gain sampled slices only because the slice count barely changed (569 vs 558) while UTF16toUTF8 left.
Calls that 600 compiles, per 200 docs: `BytesRef.<init>(CharSequence)` 4,049, `TokenFilter.<init>` 6, `Tokenizer.<init>` 1, `AttributeSource.hasAttributes` 1, `UTF16toUTF8` 1 (the rest of UTF16toUTF8 runs inside the compiled `BytesRef.<init>`). Over all 2,315 docs: 54,234.

## 3. Recipe 600 and why every answer is the same

| id | anchor (b93-30 + 570 + 590 text) | change |
|---|---|---|
| `S29-600a-fns` | `function __s3Run(l,n,y,I,desc,md){` | adds the `__s29*` functions before it |
| `S29-600b-bound-root` | Sa: `&&!__s28Ok(l,T,y)/*S28a*/){s.idx++;var Pa=` | `&&!__s28Ok(l,T,y)&&!__s29Ok(l,T,y,I,S)/*S28a*//*S29a*/){...` |
| `S29-600c-bound-run` | Sa: `\|\|l.__s28k===T.__methodDef&&!(l.__s28k=null))/*S28b*/?__s3Run(` | also takes `__s3Run` when `l.__s29k===T.__methodDef`, and clears that flag |

Log line, once per realm: `[S29] background compiled leaves: native-interface calls are checked through bound receivers (root arguments, their fields, new objects)`.

`__s29Ok` runs only where the interpreter was about to push an interpreted frame because `__s3Safe` and `__s28Ok` said no. When it returns false (always for classes outside `org/apache/lucene/`, *shortcut: Lucene only, so the blast radius equals what the offline harness covers; widen after the browser runs*), the method is interpreted exactly as before.

**Values the proof knows** (everything else is "unknown" and is handled by the unchanged S3 rule, which refuses native interfaces):
1. **Root values.** The receiver and each reference argument of the call, read at the call. A value is *bound* only if `__s29Sig` accepts it: a JS string (class `java/lang/String`), or a plain object (`typeof object`, no `__proxyHandler`, no `__samMethodMap`) whose `__cls` resolves to a class with exactly that name that is **not an interface**, not a stub, not `fallbackOnly`, not an engine class, and has no stub ancestor. **Lambdas** carry `__samMethodMap` (and an interface `__cls`), **Proxies** carry `__proxyHandler`, and native JS objects use an interface `__cls` or none. So none of them is ever bound. Their calls stay on the S3 path, which refuses native interfaces, and they are interpreted as before.
2. **Field values.** `getfield F` (reference type) on a bound object of a defined class without field traps gives the field's current value, read with the runtime's own `getField`, bound by the same `__sig` test. This needs the extra conditions below.
3. **New objects.** `new X` of a concrete defined class gives class `{X}`. This also flows through `dup`/`<init>`, through local variables (the union over every `astore` to the slot, plus the parameter if the slot is one), through `checkcast`, and through the return value of a called compiled method (the union over all its `areturn`s). Any unknown part makes the whole value unknown. The producer of a stack value is found with a backward walk that stops at any jump target or handler start, the same walk 590 uses, extended with `dup`, `new`, invokes, stores and `checkcast`.

**Dispatch.** At `invokevirtual`/`invokeinterface` with a known receiver, the targets are `_lookupMethodHierarchy(X, name, desc)` for each class X of the value. A private instance method dispatches to the owner's own method. A missing target, or one without a function or with `__abstractMethodTrap`, fails the proof. The interpreter (`En` -> found method; the own-property path `y[E]` is used only when no method is found) and compiled code (`recv.__cls === ic.cls && !__samMethodMap && !__proxyHandler ? ic.fn : icVirt -> Pa/Ra`, also lookup first) both call that same found method for such a receiver. A native target runs at `_bgNativeDepth` 1 when called from the interpreter and at 1 or more from compiled code. S26 checked that every depth test is `0===` or `>0`, so the native behaves the same.

**Why the bound values cannot change during the call.** A compiled call has no switch point, so no other thread runs inside it.
- Root values are locals or arguments: nothing outside the call can reassign them.
- Classes of objects never change.
- Field values: when the proof used any field value, it also requires that (a) **no `putfield` of a field with the same name** appears anywhere in the walked tree (checked by name, as 590 does), and (b) **every native reached is in `tools\natives600.txt`**: `Object.<init>()V`, `LinkedHashMap.isEmpty()Z`, `Objects.checkIndex(II)I`, `Math.multiplyExact(II)I`, `System.arraycopy`, `String.charAt(I)C`, `String.length()I`. I read each body with `tools\natsrc.js`: none writes a Java object field, calls back into Java or waits. So reflection, Unsafe, VarHandle, MethodHandles and Java callbacks cannot be reached.
- `new` values are fresh objects of exactly X.

**Everything else is S3's rule, kept or made stricter.** `invokedynamic` is allowed only as S26's string concat. `getstatic`/`putstatic`/`new` need an initialised, non-stub class. `invokestatic` needs an initialised class. `strInit` is refused. Natives must pass `__s3NatOk` (no `__waits`, listed argument types). Depth is at most 8. Methods with weaves are refused. 600 additionally refuses `monitorenter`/`monitorexit`/`jsr`/`ret`. The proof never touches `__s3v`/`__s3r` or 590's memo, so no other method's S3 or 590 answer changes.

**Cache.** `md.__s29c = {v: __s3V, E: [{G: guards, ok}]}`. A positive entry stores a guard for every root and field value it used: the path from the root and the expected class (or `#null`/`#bad`). It is reused only when all guards match at the call. Any class definition changes `__s3V` and clears the cache. Negative entries keep only root guards. If a proof fails without using any binding, or after 7 entries, the method is marked dead for this version. Returning false is always the old behaviour, so the caches can only cost speed, never correctness.

**Case by case, per the brief:**
- *Lambda CharSequence* (`LCS extends CharSequence`, only `length()` abstract, probe kind 3): `__samMethodMap` -> `#bad` -> not bound -> `UTF16toUTF8`/`BytesRef.<init>` interpreted. Old = new, byte-equal.
- *Proxy CharSequence* (`Proxy.newProxyInstance`, handler answers `length`/`charAt`, kind 4): `__proxyHandler` -> `#bad` -> interpreted. Equal.
- *Native JS objects with their own function properties*: `{__cls:"java/lang/CharSequence", length(), charAt(), "length()I", "charAt(I)C"}` (kind 7) is an interface -> `#bad`; `{length(), charAt()}` with no `__cls` (kind 8) -> `#bad`. Both are interpreted, and both still take the `y[E]` path at depth 0 exactly as before. A defined `MyCS` object with **added own `charAt`/`length` properties** (kind 9) *is* bound. Both paths call the class method and ignore the own properties: output equal, `br 42` in both, the class method's answer.
- *Strings, StringBuilder, CharsRef, defined MyCS* (kinds 1, 10, 0, 2): bound and compiled where the proof passes. Equal.
- *Waiting receiver* `SlowCS` (charAt sleeps every 16th char, kind 5): the walk reaches `Thread.sleep` (`__waits`) and refuses, so it stays interpreted. Yields 1,350 = 1,350.
- *Exception mid-call* `BadCS` (charAt throws `IllegalStateException("bad cs i")`, kind 6): compiled. The exception propagates through the same Sa catch. Class, message, trace length (7) and top 6 frames are equal old vs new on background. Background vs main differ by one frame (7 vs 6) in b93-30 itself, as S28 noted. That difference is not new.
- *Compiled loop limits* (2e7 back-edges, 12 s budget): a known limit that is not new, the same as S3 and 590. UTF16toUTF8 loops once per char of one term (corpus maximum 2,071 chars per document).

## 4. Offline harness and results

- Probe `S29\tools\probe\S29Probe.java` -> `S29\scratch\s29probe.jar`: S28Probe plus **mode 6**, which runs `new BytesRef(cs)` and `UnicodeUtil.UTF16toUTF8(cs,0,len,buf)` over 11 receiver kinds cycling per document (CharsRef, String, MyCS, lambda LCS, Proxy, SlowCS, BadCS, JS1, JS2, MyCS with own function properties, StringBuilder). The harness sets JS1/JS2/JS3 (`tools\h600.js`).
- Harness `S29\tools\h600.js` (S28's h590.js with S29's bridge, the probe class/jar from `S29_PROBE`/`S29_PCLS`, and counters `s29log`/`s29Compiled`). Run script `S29\tools\runall600.ps1`, raw log `S29\logs\offline-600.txt`, table `python tools\summ600.py`.

| run | translator | docs | interpreted ops | yields | S3 viol | 600 compiled | output |
|---|---|---|---|---|---|---|---|
| bg m0 | old (b93-30+570+590) | 2,315 | 70,582,958 | 0 | 0 | 0 | reference; = S28's `o-590-bg.txt` |
| bg m0 | + 600 (scratch) | 2,315 | **58,410,626** | 0 | 0 | 54,234 | **= reference, byte-equal** |
| bg m0 | **built s29 lithium page** translator | 2,315 | 58,410,626 | 0 | 0 | 54,234 | = reference (`logs\offline-built-ab.txt`) |
| main m0 | old / 600 / built | 2,315 | 0 | 0 | 0 | 0 | all = bg reference |
| bg m1 (sleeping reader) | old / 600 | 300 | 9,084,672 / 7,904,761 | **880 / 880** | 0 | 0 / 5,187 | equal |
| bg m3 (reader exceptions) | old / 600 | 300 | 1,915,868 / 1,269,257 | 0 / 0 | 0 | 0 / 1,060 | equal, traces included |
| bg m5 (reader class switches) | old / 600 | 300 | 7,887,398 / 6,707,487 | **218 / 218** | 0 | 0 / 5,187 | equal |
| bg m6 (receiver kinds) | old / 600 | 1,100 | 2,554,241 / 846,742 | **1,350 / 1,350** | 0 | 0 / 1,000 | equal, traces included |
| main m6 | old / 600 | 1,100 | 0 | 0 | 0 | 0 | equal |
| **mutation flip** m0 | 600-bound int ^ 1 | 2,315 | 58,410,719 | 0 | 0 | 54,234 | **2,316 lines differ (caught)** |
| **mutation anyrecv** m6 | bound target unproven | 1,100 | 261,938 | **0 (caught)** | 0 | 1,300 | text equal, switch points lost |
| mutation nosig m6 | lambda/Proxy/JS objects bound by `__cls` | 1,100 | 2,542,320 | 1,350 | 0 | 13 | equal: **not caught** |

`nosig` is a third, optional check. It does not change the output here, because in this runtime a lambda's or proxy's `__cls` is an interface. With the interface test still in place, lookups on it fail and the proof refuses anyway. So the interface test alone already keeps those objects out. The `__samMethodMap`/`__proxyHandler` tests are a second barrier that this probe cannot exercise separately.

**Node wall time (an open risk, not hidden):** 3 alternating pairs, m0 bg, 2,315 docs: old 7,553 / 7,231 / 6,917 ms, new 8,275 / 8,702 / 8,019 ms (about +12%). A variant where `__s29Ok` returns false at once costs nothing (6,907/7,152 vs 6,901 ms). Time inside 600's compiled calls is 75 ms per run, and proofs take 9 ms per run (155 proofs). The `--cpu-prof` comparison (`scratch\prof\*.cpuprofile`, `tools\profsum.py`) spreads the increase thinly over `_s1GetFieldIC`, bridge `nativeClasses.get`, `__s3V`, `__s3Run` and `Sa`. I did not find the cause inside the budget. Possible reasons: V8 optimises the giant `Sa` function differently, or allocation from the guard checks on positive calls adds GC.

Built page check: the lithium page's translator (dumped, then deleted) equals `scratch\translator-600.js` except for the build cache tag (`wc-cea7e8f20e` -> `wc-4a8f5a3fc7`). Its `js_bridge.js` is byte-equal to S28's. `KiroCrew.exe --check` on it: exit 0.

**With and without 580** (`S29\tools\cross580.py`; S27's recipe as it stood at 8:24:58 AM, sha256 `BBB6F7BE7C0FDAD4D643145505F32098E100C9CC807983506724A5C421271F13`, 14,088 bytes, 30 entries): 600 alone, 600 after 580, and 580 after 600 all match every anchor x1. Both orders give the same translator and bridge.

## 5. Builds

Line: S28's line (B30 b93-30 + `S26\recipes` + `S28\recipes`) + `S29\recipes` (`S29\tools\build.ps1 -kind lithium|plain`).

| | lithium | plain |
|---|---|---|
| file | `S29\build\webcraft-v31-preview-b93-30-s29-lithium.html` | `S29\build\webcraft-v31-preview-b93-30-s29.html` |
| bytes | 134,737,675 | 134,737,675 |
| sha256 | `45B9B4D1E8E50F0B81CDECAC78298D7866BAABF739178E9734730C1F98647E7B` | `DDE895953FB37F54BA88C97855E1CFB7B5D5A59E8114C182A64BD26EB63362B8` |
| recipes ok / FAIL / skip | 280 / 0 / 1 (S28: 277 / 0 / 1) | 280 / 0 / 1 |
| fuzzy lines | 60 | 59 |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build time | 71 s | 73 s |

The diff of the ok/FAIL/skip lines against S28's logs for both pages shows only `ok S29-600a-fns / S29-600b-bound-root / S29-600c-bound-run jvm:js_translator.js exact x1`.

## 6. What is left, next target (numbers)

58.4 M interpreted ops remain on the probe (82.8% of the start). The 600 proof's own refusal reasons (`tools\mkdbg.py` + `tools\why.js`, `DBG600=1`, logs `logs\why-600b.txt`/`why-600c.txt`) for the remaining hot roots:

| root | first reason it stays interpreted |
|---|---|
| `AttributeSource.getCurrentState` (so `clearAttributes`, `captureState`, `endAttributes`, `StandardTokenizer.incrementToken`, `WordDelimiterGraphFilter.incrementToken`) | `attributeImpls.values().iterator()`: the iterator comes from native `LinkedHashMap.values()`, so its class is not known (`Collection.iterator` @46) |
| `AttributeSource.restoreState` (so `ASCIIFoldingFilter`, `EnglishPossessiveFilter`, `EnglishMinimalStemFilter.incrementToken`) | `state.attribute.getClass()` on a value from a reassigned local; then `LinkedHashMap.get(Object)` with that key |
| `FlattenGraphFilter.releaseBufferedToken` / `.incrementToken` / `LowerCaseFilter.incrementToken` | slot 3 holds both the hppc iterator (`new`, known) and an `InputNode` from `RollingBuffer.get` (array element, unknown); `InputNode.tokens` is a `java.util.List` (`List.isEmpty` @258) |
| `RollingBuffer.freeBefore`, `FlattenGraphFilter.reset` | `buffer[i].reset()` -> `InputNode.reset` -> `List.clear` on a field of an array element |
| `FlattenGraphFilter.freeBefore` | `Arrays.stream(...).min()`: `IntStream` from a native |
| `AttributeSource$State.clone`, `AttributeImpl.clone` | `Object.clone()` native and `RuntimeException(Throwable)` (Throwable argument refused by `__s3NatOk`) |

**Next target: typed native returns** (one item). It needs a short, read-and-pinned table of natives whose result has a fixed plain class and that call no Java: `LinkedHashMap.values()` -> its view class, the view's `iterator()` -> its iterator class, that iterator's `hasNext()/next()`, `Object.getClass()` -> `java/lang/Class`, `LinkedHashMap.get(Object)` when the key is a `Class`. The natives live in `js_bridge.js` (`m.values=function(){...return _(t)}` near offset 877,981), so this needs S27/580 to be finished, or a read-only pin of those bodies plus a self-check in the recipe that the installed function's source is unchanged. That unlocks `getCurrentState` and `restoreState`, and with them `clearAttributes`/`captureState` and most `incrementToken` roots.
The second next target is **final-field typing for `InputNode.tokens`-style fields** (always `new ArrayList` in `<init>`). It is exact only with a write barrier: a recipe flag set by every reflective/Unsafe/VarHandle write to a final instance field of a defined class. That touches the reflection code, which is probably in the bridge.

## 7. Browser runs still to do (when tests may resume)

1. **s29L cold, Lithium page**, DevTools closed (`nocdp.py`, 240 s, 141 jars), paired with an s28L cold start under the same PC load. **First check the risk in section 4**: compare the SmartSearch worker's background ms (S23's diag 562 or the YACL/SmartSearch task background ms) and `Added 2440 ... in N ms` / `Added 404`. If s29 is not faster than s28 in the browser, hold 600. Expect `[S29]` once per realm, `[S28]` and `[S26]` once, 0 `[S3-leaf] SUSPEND`, 1 ResourceManager reload, 0 Resource reload failed, 0 Compose failed, 0 WebGPU failed.
2. **s29P cold, plain page**, the same checks.
3. **Warm start with storage kept** (`warm.py`) on Lithium: `Added 0 and updated 0` for both batches, then a few OneConfig searches whose hits must match b93-30's.
4. **F5 and settings after F5**, Settings opens, a server join with 5 minutes in the lobby: the standard checklist.

## 8. How to reproduce

```
cd S29
python tools\dump.py ..\S28-b93-tokenizer-bound\build\webcraft-v31-preview-b93-30-s28-lithium.html s28L
python tools\mk600.py ; foreach ($m in 'flip','anyrecv','nosig') { $env:MUT600=$m; python tools\mk600.py } ; $env:MUT600=''
javac --release 21 -cp ..\S26-b93-lucene-bg-compiled\scratch\lucene-core-10.5.0.jar;..\S26-b93-lucene-bg-compiled\scratch\lucene-analysis-common-10.5.0.jar -d tools\probe\out tools\probe\S29Probe.java ; jar cf scratch\s29probe.jar -C tools\probe\out .
powershell -File tools\runall600.ps1 ; python tools\summ600.py           (old vs new, modes 0/1/3/5/6, mutations)
$env:DBG600='1'; python tools\mk600.py; python tools\mkdbg.py scratch\translator-600-dbg.js scratch\tr-600-dbg2.js; KiroCrew.exe tools\why.js scratch\tr-600-dbg2.js 30 '"S29'   (refusal reasons, diagnosis only)
KiroCrew.exe tools\natsrc.js <translator> "Class.method(desc)" ...       (read native bodies for natives600.txt)
python tools\cross580.py                                                 (anchors with/without 580)
powershell -File tools\build.ps1 -kind lithium|plain
```
(Set `ELECTRON_RUN_AS_NODE=1`; `KiroCrew.exe` = `C:\Program Files\KiroCrew\KiroCrew.exe`; for h600 set `S29_PROBE=S29\scratch\s29probe.jar`, `S29_PCLS=S29Probe`.)

Not checked: any browser run (JJ online), SmartSearch's real IndexWriter path (it builds term bytes from `char[]`, not `CharSequence`, so the measured cut may be smaller there; `new BytesRef(String)` paths do benefit because strings are bound), and `PartJoinFilter`. Risks: the Node wall-time increase in section 4; the 7-native whitelist was read in this dump and must be re-read if a beta changes those bodies; the "Lucene only" root scope is a deliberate shortcut.
