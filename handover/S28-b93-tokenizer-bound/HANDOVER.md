# S28: StandardTokenizerImpl.getNextToken compiled on background threads through a receiver-bound proof (recipe 590), item it_90f2801f

Worker: kirocrew-worker, 2026-12-28 from 8:09 AM PST to about 8:35 AM PST. `S28` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S28-b93-tokenizer-bound`, `S26` = `...\handover\S26-b93-lucene-bg-compiled`.
JJ was online, so **no test Chrome or browser of any kind was started**. Everything is offline: KiroCrew's Node (`KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`), `java`/`javac`/`javap`, Python, and the build's own syntax check. All files were written in `S28`. The S26 and S27 folders were only read. Nothing was written to the Desktop. InitTest was not run. No mod work is skipped, delayed, stubbed or switched off. The slice, the frame-share cap, the loop checks, the interpreter and `__s3Chk` are unchanged.

## 1. Short answer

- **The proposal is exact once the call tree is limited to code that cannot write `y.zzReader` or run unchecked Java. 590 implements it at that width.** The pure S26 proposal (bind `zzReader`'s class, require no `putfield zzReader`) is not enough on its own. The existing S3 rule accepts natives with `Object` arguments, such as `Field.set`, `String.valueOf(Object)` (which calls back into `toString`) and native `Reader.read()` (which calls back into `this.read([CII)`). Each of those can write the field or run Java that was never checked. 590 therefore uses its own stricter walk (section 3) and allows only 10 named pure natives.
- **Recipe 590**: `S28\recipes\590-S28-tokenizer-bound-reader.json`, **sha256 `7DA2F9228B72565A410BC8A61A75CC54DE729EE491A2DAD5B0036C724B7EFFA5`**, 6,870 bytes, 3 entries, all `jvm:js_translator.js`. It goes after 570 and does not touch `js_bridge.js`, which is 580's file.
- **Offline result** (S26's harness with the real b93-30 + 570 translator and bridge, SmartSearch's analyzer chain, the 2,315 real mod-text documents): new background, old background, new main and old main are **byte-equal (2,172,864 bytes, 0 differing lines)**. That covers every token, position, offset, type, murmurhash3, BytesRefHash id and document hash. **Interpreted background ops: 94,207,204 -> 70,582,955 (-25.1%)**, and 51,323 `getNextToken` calls now run compiled. Yields, `[S3-leaf]` violations and the exception text are all the same as before (section 4).
- **The mutation checks catch both failure kinds.** A result mutation that flips the token type gives **2,315 differing lines**. A binding mutation that accepts the bound Reader target without checking it lets a Reader subclass that yields run compiled, and the yields drop **from 880 to 0 and from 218 to 0**.
- **Builds:** both pages built: 277 ok, 0 FAIL, 1 skip. Syntax check ok. `cmplog` against S26's logs shows only the three 590 lines.
- **Next target:** native interfaces (S26 target 2). With 590 in place, the filter chain is now the biggest interpreted part (section 6).

## 2. What runs where (sampled top background frame, 200 docs, `S26_SAMPLE=1`)

| top frame at slice end | b93-30 + 570 | + 590 |
|---|---|---|
| `StandardTokenizerImpl.getNextToken` | 156 | **0** |
| `FlattenGraphFilter.releaseBufferedToken` | 86 | 110 |
| `UnicodeUtil.UTF16toUTF8` (CharSequence) | 63 | 58 |
| `FlattenGraphFilter.incrementToken` | 55 | 50 |
| `ASCIIFoldingFilter.incrementToken` | 40 | 32 |
| slices in total | 649 | 558 (-14%) |
| interpreted ops (200 docs) | 7,171,016 | 5,352,781 (-25.4%) |

The output is byte-equal (`scratch\o-old-bg200s.txt` = `scratch\o-590-bg200s.txt`).

## 3. Recipe 590 and why it gives the same answers

Generator: `S28\tools\mk590.py`. It asserts each anchor x1 against `S28\src\s26L\jvm_js_translator.js`, which was dumped from S26's lithium page (b93-30 + 570).

| id | anchor | change |
|---|---|---|
| `S28-590a-fns` | `function __s3Run(l,n,y,I,desc,md){` | adds `__s28E/__s28P/__s28T/__s28S/__s28F/__s28W/__s28Ok` before it |
| `S28-590b-bound-root` | Sa: `t.frames.length<96&&!__s3Safe(l,T.__clsObj,T.__methodDef)){s.idx++;var Pa=` | `...&&!__s3Safe(...)&&!__s28Ok(l,T,y)){...` |
| `S28-590c-bound-run` | Sa: `var Ua=T.__isCompiled?(T.__methodDef&&!0===T.__methodDef.__s3r&&...?__s3Run(` | also takes `__s3Run` when `l.__s28k===T.__methodDef`, and clears that flag |

Log line, once per realm: `[S28] background compiled getNextToken: StandardTokenizerImpl.zzReader is bound to its runtime class <R>`.

`__s28Ok` is called only where the interpreter was about to push an interpreted frame because `__s3Safe` said no. It returns false right away unless the callee is exactly `org/apache/lucene/analysis/standard/StandardTokenizerImpl.getNextToken()I`. When it returns false, getNextToken is interpreted exactly as before. It returns true only when all of these hold:

1. **Receiver.** The class is final and has no field traps. `y` is a plain object of that class: no `__proxyHandler`, no `__samMethodMap`.
2. **Binding.** `r = l.getField(y, B, "zzReader", "Ljava/io/Reader;")`, read with the runtime's own field read. `r` is a plain object. Its runtime class `R` is defined, concrete, not native, not an engine class, not a stub and has no stub ancestor.
3. **Proof (`__s28W`, depth up to 8 as in `__s3Chk`).** The walk never reads or writes `__s3Chk`'s memo (`__s3v`/`__s3r`), so it cannot change any other method's S3 answer. It refuses:
   - `invokedynamic`, `monitorenter`/`monitorexit`, `jsr`/`ret`, `anewarray`, `multianewarray`, `checkcast`, `instanceof`;
   - `ldc` of anything other than int, float, long, double or String (so no class, MethodHandle, MethodType or condy constant: nothing that loads a class or runs a bootstrap);
   - `getstatic`/`putstatic`/`new` of a class that is not initialised or is a stub (the same as `__s3Chk`, so no `<clinit>` can run);
   - `getfield`/`putfield` on a native or engine class, or on a field with a native trap;
   - **any `putfield` of a field named `zzReader`**, whatever the owner. The check is by name, which also covers code with access checks off;
   - any native other than these 10, or one marked `__waits`: `Character.codePointAt([CII)I`, `Character.charCount(I)I`, `Character.isHighSurrogate(C)Z`, `System.arraycopy`, `Math.min(II)I`, `String.getChars(II[CI)V`, `String.charAt(I)C`, `String.length()I`, `IOException.<init>(String)`, `Error.<init>(String)`. I read their translator bodies: they work on primitives, arrays and strings only, write no object field and call no Java. Their only object effect is creating exceptions. **So the tree cannot reach reflection, Unsafe, VarHandle, MethodHandle, or a native that calls back into Java** (for example native `Reader.read()`, which a subclass that overrides only `read([CII)` would inherit; 590 refuses that case);
   - every compiled target must pass the same walk. Virtual targets come from the existing `__s3Targets`, which covers every loaded subclass.
4. **Bound sites.** A method is *bound* only if it is an instance method of `StandardTokenizerImpl` that was entered with receiver `y`, and **it never stores to local 0** (`istore/astore/... 0`, `*store_0`, `iinc 0`). `__s28S` finds each call's receiver with a backward stack walk. The walk crosses only straight-line instructions whose stack effect it knows, and it stops if any jump target or handler start lies between the producer and the call. A receiver proven to be `aload_0` on a `StandardTokenizerImpl` method keeps the callee bound (`getNextToken` @148 -> `zzRefill`). A receiver proven to be `aload_0; getfield StandardTokenizerImpl.zzReader` dispatches to exactly `R`'s method (`zzRefill` @129 `read([CII)I` and @209 `read()I`). Anything else is checked the unbound way, through all subclasses. The result is cached on the method under `{__s3V, R}`, so it is proven again whenever a class is defined or the reader class changes.

**Why this is exact, case by case:**
- **Field writes.** Bytecode: there is no `putfield zzReader` in the tree. Reflection, Unsafe and VarHandle can only be reached through natives, and only the 10 pure natives are allowed. Callbacks: none of the allowed natives runs Java, and class init cannot run. Other threads: a compiled call is one synchronous JS call with no switch point. No fiber, timer or main-thread code runs inside it. So `y.zzReader` is `r` at every bound site, `r`'s class cannot change, and virtual dispatch on `r` resolves through the same `_lookupMethodHierarchy(R, ...)`.
- **Switch points.** The interpreter can only switch threads between instructions of interpreted frames (the 1024-op slice check, `_monHeld`, interrupts at slice start). The compiled tree has no waiting native and no monitor, so it holds no switch point the interpreted path would have used to block. Any Reader that can wait (Thread.sleep and so on) makes the proof fail, and that path stays interpreted. Measured: yields are 880 = 880 (sleeping reader) and 218 = 218 (mixed readers).
- **Exceptions mid-call.** The compiled code runs the same bytecode, so field and array state at the throw is the same. The exception propagates through the same `catch` in Sa (`throw s.idx=O,e`) into the interpreted caller's handlers. Measured over 300 documents with a reader that returns 0 characters (zzRefill throws `IOException`) and a reader that throws its own `IOException` mid-stream, 1,234 bound calls: class, message, **stack-trace length and the top 6 frames** are identical old vs new (`scratch\o-old-bg-m3.txt` = `scratch\o-590-bg-m3.txt`). Side note, not new: background vs main already differ by one trace frame (11 vs 10) in b93-30 itself.
- **Limits.** The slice (1 ms steps), the frame-share cap, `frames.length<96` and the interpreter are untouched. Shortcut, a known limit that is not new: a compiled call on a background thread is subject to the compiled loop limits (2e7 back-edges per loop, 12 s loop budget), as every S3 leaf and every main-thread call of the same method already is. getNextToken loops once per character inside one call. Only a single run of millions of separator characters in one document could reach 2e7. The largest document in the corpus is 2,071 chars, about 10,000 times below that. Upgrade if a mod ever tokenizes multi-megabyte separator runs: add a remaining-input guard to `__s28Ok`.

## 4. Offline harness and results

- Probe `S28\tools\probe\S28Probe.java` -> `S28\scratch\s28probe.jar`. It is S26Probe plus these modes:
  - **3**: `BadReader`, a defined leaf Reader that returns 0 chars or throws `IOException("bad reader")` after 5-41 chars;
  - **5**: per document, the reader cycles through `ReusableStringReader`, native `java.io.StringReader`, defined leaf `FastReader` and sleeping `SlowReader`, so the bound class changes between calls;
  - **1**: as in S26, `SlowReader` sleeps in every read, which is the yielding Reader subclass.
- Harness `S28\tools\h590.js`: S26's `h570.js` with the S28 probe. It also counts `getNextToken` compiled calls made from background frames (`gntCompiled`) and `[S28]` log lines. The run script is `S28\tools\runall.ps1`, the raw log is `S28\logs\offline-590.txt`, and the table comes from `S28\tools\summ.py`.

| run | translator | docs | interpreted ops | yields | S3 viol | getNextToken compiled | output |
|---|---|---|---|---|---|---|---|
| bg m0 | b93-30 + 570 | 2,315 | 94,207,204 | 0 | 0 | 0 | reference |
| bg m0 | + 590 (scratch) | 2,315 | **70,582,955** | 0 | 0 | 51,323 | **= reference, byte-equal** |
| bg m0 | **built s28 page** translator | 2,315 | 70,582,955 | 0 | 0 | 51,323 | = reference, byte-equal |
| main m0 | old / 590 / built | 2,315 | 0 | 0 | 0 | 0 | all = bg reference |
| bg m0 | S26's own built-page output `S26\scratch\o-built-bg.txt` | | | | | | = reference |
| bg m1 (sleeping reader) | old / 590 | 300 | 9,084,669 / 9,084,669 | **880 / 880** | 0 | 0 / 0 (refused) | equal |
| bg m3 (exceptions) | old / 590 | 300 | 2,458,557 / 1,915,865 | 0 / 0 | 0 | 0 / 1,234 | equal, traces included |
| bg m5 (class switches) | old / 590 | 300 | 9,077,100 / 7,887,395 | **218 / 218** | 0 | 0 / 2,543 | equal |
| **mutation nocheck** m1 / m5 | bound target accepted unchecked | 300 | 6,791,441 / 7,324,814 | **0 / 0 (caught)** | 0 | 4,902 / 3,757 | text equal, switch points lost |
| **mutation flip** m0 | bound call returns type ^ 1 | 2,315 | 70,582,955 | 0 | 0 | 51,323 | **2,315 lines differ (caught)** |

Built page check: the built lithium page's translator (dumped, then deleted) equals `scratch\translator-590.js` except for the build cache tag (`wc-870050593a` -> `wc-cea7e8f20e`). `js_bridge.js` is equal to S26's. `KiroCrew.exe --check` on it: ok.

**With and without 580** (`S28\tools\cross580.py`, using S27's recipe as it stood at about 8:25 AM, sha256 `1FB8125E...6617`, 13,234 bytes): 590 alone, 590 after 580, and 580 after 590 all give every anchor x1, and both orders produce the same translator and bridge. 590's anchors are in the S3/Sa code, which 580 does not touch.

## 5. Builds

Line: S26's line (B30's b93-30 line + `S26\recipes`) + `S28\recipes` (`S28\tools\build.ps1 -kind lithium|plain`).

| | lithium | plain |
|---|---|---|
| file | `S28\build\webcraft-v31-preview-b93-30-s28-lithium.html` | `S28\build\webcraft-v31-preview-b93-30-s28.html` |
| bytes | 134,734,599 | 134,734,599 |
| sha256 | `EFEE21D02436D0B91211060E0A485DBFA11F800CA3F7C50EC33179BAB8537C34` | `3DD2803F070B55AB209480C6ED95D92C7C05D4070A85812953060C3AA2ADF62D` |
| recipes ok / FAIL / skip | 277 / 0 / 1 (S26: 274 / 0 / 1) | 277 / 0 / 1 |
| fuzzy lines | 59 (same as S26) | 58 (same) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build time | 75 s | 69 s |

`B30\tools\cmplog.py` against S26's logs, for both pages: the only lines that differ are `ok S28-590a-fns / S28-590b-bound-root / S28-590c-bound-run jvm:js_translator.js exact x1`.

## 6. What is left, next target

- With 590, 70.6 M interpreted ops remain on the probe, mostly the filter chain: `FlattenGraphFilter.releaseBufferedToken`/`incrementToken` (160 of 558 sampled slices), `UnicodeUtil.UTF16toUTF8(CharSequence)` (58), `ASCIIFoldingFilter`, `WordDelimiterGraphFilter` and the `AttributeSource` state copies.
- **Next target: native interfaces** (S26 target 2: `Map.isEmpty` in `AttributeSource.hasAttributes`, `Iterator.hasNext`, `CharSequence.charAt/length`). These block every `incrementToken` and `UTF16toUTF8(CharSequence)`. The proof must cover lambda objects (`__samMethodMap`), Proxy classes (`__proxyHandler`) and native objects with own function properties (the `y[E]` path in Sa, which runs at `_bgNativeDepth` 0). A receiver binding like 590's would also work there: `CharTermAttributeImpl` is the real `CharSequence` in `UTF16toUTF8`.
- In the browser realm, SmartSearch's tokenizer reader is `ReusableStringReader` (from `Analyzer.tokenStream(String,String)`; SearchAnalyzer has no CharFilter). It passed every check offline with the same bridge, so `[S28] ... ReusableStringReader` should appear once.

## 7. Browser runs still to do (when tests may resume)

1. **s28L cold, Lithium page**, DevTools closed (`nocdp.py`, 240 s, 141 jars), paired with an s26L (or b93-30-lithium) cold start under the same PC load. Expect `[S28] ... bound to its runtime class org/apache/lucene/analysis/ReusableStringReader` once per realm, `[S26]` once, 0 `[S3-leaf] SUSPEND`, 1 ResourceManager reload, 0 Resource reload failed, 0 Compose failed, 0 WebGPU failed. Compare SmartSearch `Added 2440 ... in N ms` and `Added 404`, the lobby time, and the YACL task's background ms.
2. **s28P cold, plain page**, the same checks.
3. **Warm start with storage kept** (`warm.py`) on Lithium: `Added 0 and updated 0` for both batches. Then a few OneConfig searches whose hits must match b93-30's.
4. **F5 and settings after F5**, Settings opens, a server join with 5 minutes in the lobby: the standard checklist.

## 8. How to reproduce

```
cd S28
python tools\dump.py ..\S26-b93-lucene-bg-compiled\build\webcraft-v31-preview-b93-30-s26-lithium.html s26L
python tools\mk590.py ; $env:MUT590='nocheck'; python tools\mk590.py ; $env:MUT590='flip'; python tools\mk590.py ; $env:MUT590=''
javac --release 21 -cp <S26\scratch lucene jars> -d tools\probe\out tools\probe\S28Probe.java ; jar cf scratch\s28probe.jar -C tools\probe\out .
powershell -File tools\runall.ps1 ; python tools\summ.py           (old vs new, modes 0/1/3/5, mutations)
python tools\mkdbg590.py ; KiroCrew.exe tools\why590.js "<text>" <mode>   (site map + refused methods, diagnosis only)
python tools\cross580.py                                           (anchors with/without 580)
powershell -File tools\build.ps1 -kind lithium|plain
```

Not checked: any browser run (JJ online), SmartSearch's real IndexWriter path, and other mods' use of StandardTokenizer in the browser realm. There are none offline. Risks: the 10-native list was checked against the translator bodies in this dump; if a later beta changes one of them to call back into Java, the list must be re-read. The 2e7 loop-limit case in section 3 is the one documented behaviour difference, and it needs a pathological input.
