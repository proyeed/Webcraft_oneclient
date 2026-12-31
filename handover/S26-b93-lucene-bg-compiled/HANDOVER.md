# S26: run hot Lucene methods compiled on background threads, same answers (recipe 570), item it_5f34cd25

Worker: kirocrew-worker, 2026-12-28 7:48 to about 8:10 AM PST. `S26` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S26-b93-lucene-bg-compiled`, `H` = `...\webcraft-goal\handover`.
JJ was online, so **no test Chrome or browser of any kind was started**. Everything is offline: KiroCrew's Node (`KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`), the JDK's `java`/`javac`/`javap`, Python, and the build's own syntax check. Everything was written in `S26`. Nothing was written to the Desktop or another task's folder. InitTest was not run. No mod work is skipped, delayed, stubbed or switched off. The background slice, frame-share cap, loop checks and the interpreter itself are unchanged.

## 1. Short answer

- **Why Lucene runs interpreted on background threads.** b93-30 already has a rule that runs a callee as compiled JS from an interpreted background frame: S3's `__s3Safe` / `__s3Chk` in `js_translator.js` (it extends S2's 060). It must prove that the callee's whole call tree can never wait. It refused two things that Lucene's hot code needs:
  1. **Any virtual call whose owner is a native class**, unless the class is `String` or final (`__s3Targets`: native -> `null`). `StringHelper.murmurhash3_x86_32` calls `VarHandle.get([BI)I` (`BitUtil.VH_LE_INT`). `StandardTokenizerImpl.zzRefill` calls `Reader.read([CII)I`.
  2. **Any `invokedynamic`.** `ArrayUtil.oversize` builds its error message with a string-concat indy. That blocks every `ArrayUtil.grow` caller, for example `RollingBuffer.get` in `FlattenGraphFilter`.
  The same rule also refuses **native interfaces** (`Map.isEmpty` in `AttributeSource.hasAttributes`, `Iterator.hasNext`, `CharSequence.charAt` in `UnicodeUtil.UTF16toUTF8(CharSequence,…)`). Those reasons came from `tools\why.py`, which replays the rule over the real Lucene bytecode, and were confirmed in the real translator under Node (section 4).
- **Recipe 570** (`S26\recipes\570-S26-bg-leaf-native-class-cha.json`, **sha256 `EEF8D065642A0D87767096B3C55FE35D0F6202A98C3E29C4B848568ABD492EF2`**, 3,694 bytes, 3 entries) widens the rule in exactly two places. Both are proven in section 3:
  - **Native classes, not interfaces:** the possible targets are the class's own native method plus the method each subclass resolves to. Subclasses are found through the subclass index the rule already uses for defined classes. Every target then goes through the unchanged per-target check: a native must not be a waiting native and may take only primitive, array or listed value arguments, and a defined override must pass the full check itself.
  - **String-concat indy** with only `I/J/Z/B/S/C/String` arguments and no constants beyond the recipe text.
- **Offline result** (real b93-30 translator and bridge in Node, the shipped page's own translator, SmartSearch's analyzer chain over 2,315 documents of real mod text, 298,431 chars, about 54,000 tokens): **0 differences**. Old background, new background, old main thread and new main thread give byte-equal output (2,172,864 bytes). That covers every token, position, offset, type, murmurhash3 and BytesRefHash id. The PC JVM gives the same output except for one probe line, which is a separate Webcraft bug present in every Webcraft path (section 5). **Interpreted background ops: 142,338,542 -> 94,026,006 (-33.9%)**, and the background wall time in Node went from 10.3 s to 7.1-8.0 s. Thread switches: the same. 0 `[S3-leaf] SUSPEND` violations.
- **The mutation checks catch wrong answers.** (a) A result mutation, where the new compiled path returns murmurhash ^ 1, gives 2,316 different lines. (b) A rule mutation, where 570 ignores subclasses, compiles a call whose `Reader` subclass sleeps. The real fiber yields drop from **663 to 0**, against 663 for both old and 570.
- **This is not the full cut.** `StandardTokenizerImpl.getNextToken` still runs interpreted. Its `Reader.read` reaches every loaded Reader subclass (Lucene CharFilters, plus other mods' readers such as twelvemonkeys `CompoundReader` and snakeyaml `UnicodeReader`), and the proof fails deeper down. The filter chain's `incrementToken` methods stay interpreted because of the native interfaces. Section 6 names the next target with numbers.

## 2. What runs where now (sampled top background frame, 200 docs, `S26_SAMPLE=1`)

| top frame at slice end | b93-30 | + 570 |
|---|---|---|
| `StandardTokenizerImpl.getNextToken` | 135 | 166 |
| `StringHelper.murmurhash3_x86_32` | 89 | **0** (compiled inside `BytesRefHash.add`) |
| `RollingBuffer.get` | 92 | **0** (compiled) |
| `FlattenGraphFilter.releaseBufferedToken` / `.incrementToken` | 85 / 54 | 87 / 51 |
| `UnicodeUtil.UTF16toUTF8` (CharSequence) | 66 | 71 |
| `RollingBuffer.freeBefore` | 51 | 34 |
| slices in total (1 ms steps) | 926 | 654 |

The Python model with **all 140 mod jars and their nested jars** (`S26_ALL=1 S26_MODE=570 python tools\why.py ...`) still says COMPILED-OK for `murmurhash3_x86_32([BIII)I`, `BytesRefHash.add` and `RollingBuffer.get`. No mod class extends `VarHandle`, and no ArrayUtil path is blocked. So the same methods should switch in the browser realm. `getNextToken` stays INTERPRET there, through other mods' Reader subclasses.

## 3. Recipe 570 and why every answer is the same

Generator: `S26\tools\mk570.py` (it asserts each anchor x1 against the b93-30 dump). Target `jvm:js_translator.js`, the same for both pages and both realms.

| id | anchor (b93-30 text) | change |
|---|---|---|
| `S26-570a-fns` | `function __s3Safe(l,c,m){` | adds `__s26Nat` and `__s26Cat` before it |
| `S26-570b-native-class-targets` | the native branch of `__s3Targets` (`...?[f]:null}`) | `...?[f]:__s26Nat(l,C,name,desc,f)}` |
| `S26-570c-concat-indy` | `__s3Chk`'s `if(186===u){ok=!1;break}` (+ the rest of that loop head, for uniqueness) | `if(186===u){if(!__s26Cat(c,P[o.idx])){ok=!1;break}continue}` |

Log line, once per realm: `[S26] background compiled leaves: native-class calls are checked through their subclasses, string-concat invokedynamic is allowed`.

`__s26Nat` returns `null`, which keeps the old answer, unless all of these hold:
- the target method `f` was found on `C` and is a native function;
- `C` is native, is **not an interface**, is not an engine class (`_eng`), a stub or a fallback, and is not `Object`;
- **every** native class other than `Object` has a `superName` (checked once per native-class count; b93-30 has 4,044 natives, 897 interfaces and 0 classes without one), so the subclass index cannot miss a native subclass;
- no stub, fallback or engine class appears in the subtree, and the subtree has at most 4096 classes.

Then the targets are `[f]` plus `_lookupMethodHierarchy(S, name, desc, true)` for every subclass `S`. The existing `__s3Fn` checks each target: `__waits` natives and natives with object arguments outside the list are refused, and defined overrides are checked recursively up to the same depth 8. The result is cached in the existing `__s3cha` map under the existing `__s3V` version, so any class definition re-checks it.

Why the old and new paths give the same results and the same thread switches:
- **Natives behave the same.** In the old path, `Sa` calls a native with `_bgNativeDepth=1` (`!0!==T.__waits&&(l._bgNativeDepth=1)`). A compiled leaf runs inside `_callFound`, which raises `_bgNativeDepth` by one, so a native inside it sees depth 1 or more. I read all 37 `_bgNativeDepth` sites in `js_translator.js` and `js_bridge.js`. Every one tests only `0===` or `>0`, so a non-waiting native does exactly the same thing at depth 1 or 2. That includes any Java it calls back into, which already runs compiled in the old path. So what a native does inside does not matter. Only which code can be reached matters, and the subclass walk covers that.
- **Why interfaces are refused.** Lambda objects carry the interface name as `__cls` (`ft()` in the bridge), and Proxy classes live outside the subclass index (`_proxyClasses`). Neither can be a subclass of a class.
- **Concat:** with only primitive and String arguments, the compiled form (`String(x|0)`, ...) and the interpreter's `_invokeDynamic` -> `jvmToString` call no Java code and load no class. Constants other than the recipe (`\u0002`, class constants) are refused.
- **Thread switches:** compiled leaves have no switch point inside them, which is a subset of the interpreter's switch points. Any callee that could wait is still interpreted. The harness checks this with the real fiber-yield count (section 4).
- **Limits that apply to compiled code on background threads in general, not new with 570:** the compiled loop budget (2e7 back-edges per call) also applies. The hot methods here run short loops per token or term.

## 4. Offline harness and its results

- `S26\tools\probe\S26Probe.java` builds into `S26\scratch\s26probe.jar`. It mirrors `org/polyfrost/smartsearch/index/SearchAnalyzer.createComponents` with `splitCompounds=true`: StandardTokenizer -> WordDelimiterGraphFilter(227) -> FlattenGraphFilter -> LowerCaseFilter -> ASCIIFoldingFilter -> EnglishPossessiveFilter -> EnglishMinimalStemFilter. It leaves out SmartSearch's Kotlin `PartJoinFilter`, which is used only for `*_joins` fields. For every token it prints the term, position increment, position length, offsets, type, `murmurhash3_x86_32(BytesRef)`, `BytesRefHash.add` id, plus a hash of each document's UTF-8 bytes.
  - Mode 1 tokenizes through a defined Reader that sleeps.
  - Mode 2 calls `readAll(Reader)`, which is a leaf except for one `Reader.read([C)I` call, on a `SlowReader` that overrides it with `Thread.sleep`.
- Documents: `tools\mkdocs.py` produced 2,315 documents (298,431 chars) from the `assets/*/lang/en_us.json` values of the 140 mod jars. These are the config titles and descriptions that make up much of SmartSearch's OneConfig corpus.
- `S26\tools\h570.js` loads the dumped page's **real `js_translator.js` and `js_bridge.js`** into Node (`createRuntime` + `install`). It loads `lucene-core-10.5.0.jar`, `lucene-analysis-common-10.5.0.jar` (extracted from `smartsearch-1.2.2.jar`) and the probe with `loadJar`. Then it runs the probe either on the main thread (compiled) or on a real Java `Thread` (background fiber, interpreted by `Sa`, stepped by `stepBackgroundThreads`). It counts interpreted ops, compiled calls, `_bgYieldSleep` yields and `[S3-leaf]` violations. `tools\cmp.py` compares outputs byte for byte.

| run (2,315 docs unless noted) | translator | output vs reference | interpreted ops | Node ms | yields | S3 violations |
|---|---|---|---|---|---|---|
| main | b93-30 | = PC JVM except `appendCS` line | 0 | 812 | 0 | 0 |
| bg | b93-30 | = b93-30 main, byte-equal | 142,338,542 | 10,256 | 0 | 0 |
| bg | **built s26 page translator** | = b93-30 bg, byte-equal | **94,026,006** | 7,966 | 0 | 0 |
| main | built s26 page translator | = b93-30 main, byte-equal | 0 | 844 | 0 | 0 |
| bg | scratch 570 (same recipe) | = b93-30 bg | 94,026,003 | 7,068 | 0 | 0 |
| bg mode 1, 100 docs | b93-30 / 570 / mutation nosub | all equal | 5,044,993 / 3,340,093 / 3,340,093 | | 301 / 301 / 301 | 0 |
| bg mode 2, 200 docs | b93-30 / built s26 | equal | 37,666 / 37,666 | | **663 / 663** | 0 |
| **mutation nosub**, mode 2 | 570 without subclasses | text equal, **switch points lost** | 5,619 | | **0** (caught) | 0 |
| **mutation flip** | 570 path returns murmurhash ^ 1 | **2,316 lines differ** (caught) | 94,026,003 | | 0 | 0 |

The built page's translator was dumped (`tools\dump.py`). It equals the b93-30 translator with the three 570 replacements applied; the only other difference is the build cache tag string (`wc-316e20ee7b` -> `wc-870050593a`). `js_bridge.js` is unchanged. `KiroCrew.exe --check` on it returned ok.

## 5. Builds

Line: B30's line plus `S26\recipes` (`S26\tools\build.ps1 -kind lithium|plain`).

| | lithium | plain |
|---|---|---|
| file | `S26\build\webcraft-v31-preview-b93-30-s26-lithium.html` | `S26\build\webcraft-v31-preview-b93-30-s26.html` |
| bytes | 134,732,407 | 134,732,407 |
| sha256 | `3FCCDEB7A42DFCDC8301C7D1B79422152470FE5FE39A3EBA4AB30FB6FA38F3E6` | `FD111D14101C2FEB6BC125793F60C9C6811CF9C89E07C5A0AA1954343BD449D7` |
| recipes ok / FAIL / skip | 274 / 0 / 1 (b93-30: 271 / 0 / 1) | 274 / 0 / 1 |
| fuzzy lines | 58 (same as b93-30) | 57 (same) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| log | `S26\logs\build-lithium.log` (68 s) | `S26\logs\build-plain.log` (76 s) |

B30's `cmplog.py` against B30's logs gives the same result for both pages. The only lines that differ are the three new `ok S26-570a-fns / S26-570b-native-class-targets / S26-570c-concat-indy jvm:js_translator.js exact x1`.

**A separate bug found on the way (not fixed, not in this item):** in Webcraft, `StringBuilder.append(CharSequence)` with a *defined* CharSequence (here Lucene's `CharsRef`) appends `org.apache.lucene.util.CharsRef@1d58596c` instead of the characters. On a PC it appends `probe`. It happens on both the main thread and background threads, with and without 570 (probe line `appendCS`). Any mod that appends a CharTermAttribute, CharsRef or similar to a StringBuilder gets wrong text.

## 6. What is left, next target (numbers)

- With 570, about 66% of the probe's interpreted ops remain. The biggest remaining items: `getNextToken` (166 of 654 sampled slices), the filter chain's `incrementToken` and `releaseBufferedToken` (about 170), `UTF16toUTF8(CharSequence)` (71), and `AttributeSource` state copies.
- **Next target 1: `StandardTokenizerImpl.getNextToken`.** Its only blocker is `zzRefill`'s `this.zzReader.read(...)`. In SmartSearch that reader is always Lucene's `ReusableStringReader` (from `Analyzer.tokenStream(String,String)`; no CharFilter in `SearchAnalyzer`). An exact rule would bind the receiver at the call site: when the interpreter calls `getNextToken` on `y`, check `y.zzReader`'s runtime class and prove the call tree with that class as the only `Reader.read` target. This is valid because a compiled call has no switch points, so no other thread can change the field during it, and the call tree must contain no `putfield zzReader`. That is a new analysis and needs its own item and diag.
- **Next target 2: native interfaces** (`Map.isEmpty`, `Iterator.hasNext`, `CharSequence.charAt/length`). These need a proof that covers lambda objects, Proxy classes and native JS objects with their own function properties. In the old path, `Sa` calls `y[E]` with `_bgNativeDepth` 0, so those calls are not the same as a compiled call. One way: accept only non-functional interfaces with no proxy class implementing them, and run the native own-function case through the same `_bgNativeDepth=1` path. This would unblock the whole filter chain.
- **Not modeled offline:** IndexWriter, stored fields, MD5 and postings in SmartSearch's real `ingest` (the probe covers tokenizing and hashing only). So I could not check index files byte for byte offline. Lucene writes random segment ids and a timestamp into `.si`/`segments_N`, so two cold starts never give byte-equal files, even on one build. The browser runs below compare the parts that can be compared.

## 7. Browser runs still to do (when tests may resume)

1. **s26L cold, Lithium page**, DevTools closed (`nocdp.py`, 240 s, 141 jars), paired with a b93-30-lithium cold start under the same load. Expect `[S26]` once per realm and 0 `[S3-leaf] SUSPEND`, plus 1 ResourceManager reload, 0 Resource reload failed, 0 Compose failed and 0 WebGPU failed. Compare SmartSearch `Added 2440 ... in N ms` (b93-29/30: 80.7-85.1 s) and `Added 404` (about 52 s), the lobby time, and the YACL task's background ms.
2. **s26P cold, plain page**, the same checks (nobody has started a plain page with 550 + 560 + 570 yet).
3. **Warm start with storage kept** (`warm.py`) on Lithium: `/smartsearch-db` restored, `Added 0 and updated 0` for both batches, ingest times compared with S24/S25. Then run a few OneConfig searches and check that the hits are the same as b93-30's. This replaces the index byte check, which random segment ids make impossible.
4. **F5 and settings after F5**, Settings opens, a server join with 5 minutes in the lobby: the standard checklist.
5. Optional: S23's diag 562 on the s26 page, to see the SmartSearch worker's background ms per 5 s.

## 8. How to reproduce

```
cd S26
python tools\dump.py <page> base                      (S26\src\base; deleted at the end)
python tools\mk570.py ; $env:MUT570='nosub'; python tools\mk570.py ; python tools\mkflip.py
python tools\mkdocs.py                                (scratch\docs.txt)
javac --release 21 -cp scratch\lucene-core-10.5.0.jar;scratch\lucene-analysis-common-10.5.0.jar -d tools\probe\out tools\probe\S26Probe.java ; jar cf scratch\s26probe.jar -C tools\probe\out .
   (the lucene jars come from smartsearch-1.2.2.jar META-INF/jars)
$env:ELECTRON_RUN_AS_NODE='1'; & "C:\Program Files\KiroCrew\KiroCrew.exe" tools\h570.js <translator.js> main|bg scratch\docs.txt <out> [0|1|2] [maxDocs]
python tools\cmp.py <a> <b>
$env:S26_MODE='570'; $env:S26_ALL='1'; python tools\why.py [Class.method(desc) ...]     (rule replay over the bytecode)
powershell -File tools\build.ps1 -kind lithium|plain
```

Not checked: any browser run (JJ online), SmartSearch's real IndexWriter path, and `PartJoinFilter`. Risk: 570 assumes every native class names its superclass. The recipe checks this itself and falls back to the old answer when one does not. It also assumes the existing rule's per-target native check (`__waits`, argument types) is sound, which 570 does not change.
