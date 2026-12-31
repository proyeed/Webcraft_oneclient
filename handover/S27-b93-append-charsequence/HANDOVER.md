# S27: Java CharSequence arguments read as Java specifies (recipe 580), item it_51a9fb5d

Worker: kirocrew-worker, 2026-12-28 from 8:09 AM PST. `S27` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S27-b93-append-charsequence`, `H` = `...\webcraft-goal\handover`.
JJ was online, so **no test Chrome or browser of any kind was started**. Everything is offline: KiroCrew's Node (`KiroCrew.exe` with `ELECTRON_RUN_AS_NODE=1`), the JDK (`javac --release 21`, Temurin 25.0.5 runtime as the PC reference), Python, and the build's own syntax check. Everything was written in `S27`. Nothing was written to the Desktop or another task's folder. InitTest was not run. No mod code is skipped, stubbed or switched off.

## 1. Short answer

- **Cause.** b93-30 turned a CharSequence argument into text with a JS-side conversion in many places. The bridge's StringBuilder/StringBuffer (`function U` in `js_bridge.js`) and String methods used `Zm()`, which for a defined (mod) object returns the object's JS `toString`, i.e. `pkg.Class@hash`. Other places used `asJsString` (`[object Object]`) or Java `toString()` where Java reads `length()`/`charAt()`. The same wrong text came out on the main thread and on background threads, with or without 570. Strings and native CharSequences were not affected.
- **Recipe 580** `S27\recipes\580-S27-charsequence-spec.json`, **sha256 `BBB6F7BE7C0FDAD4D643145505F32098E100C9CC807983506724A5C421271F13`**, 14,088 bytes, 30 entries (19 in `js_translator.js`, 11 in `js_bridge.js`). Every anchor matches exactly once on b93-30 and on b93-30 + S26's 570 (`tools\mk580.py` asserts both). Log line, once per realm: `[S27] CharSequence arguments are read through length()/charAt()/toString() as Java specifies`.
- **Probe result** (`tools\probe\S27Probe.java`, 716 lines = 65 operations x 11 inputs, plus a count line): **580 == PC JVM with 0 differences**, on the main thread and on a background thread, without and with 570. That also holds for the built page's own translator and bridge. Old b93-30: **284 differing lines** (same with 570). **Mutation check:** if 580's chars helper reads `toString()` for defined objects, **169 lines differ**, so the harness catches a wrong result.
- **Regression on S26's Lucene run** (SmartSearch analyzer chain, 2,315 documents, 2.17 MB output): before, there was 1 difference from the PC (`appendCS`). With 580 there are **0 differences** on main and background, with and without 570. The token, offset, hash and BytesRefHash output is unchanged.

## 2. What Java calls, and what 580 changes (JDK 21/25 sources)

Helpers added to the runtime object (anchored before `jvmToString`):
- `_s27D(x)`: true for a defined class, a Proxy or a lambda object. String, String objects and native classes return false.
- `_s27Chars(x[,s,e])`: Java's view of the characters. A defined CharSequence is read through `length()` and `charAt(i)` with `invokeInterface`. Everything else keeps the old path (a native CharSequence's `toString()` equals its chars).
- `_s27Len`, `_s27Sub(x,a,b)` = `x.subSequence(a,b).toString()`.

| Java path | Java reads | 580 entry |
|---|---|---|
| `StringBuilder/StringBuffer.<init>(CS)`, `append(CS)`, `append(CS,int,int)` (+ IndexOutOfBounds `start s, end e, length n`), `insert(int,CS)`, `insert(int,CS,int,int)` (was missing) | length/charAt | 580k-o (bridge `U`) |
| `StringBuilder.subSequence`, `chars()`, `codePoints()` (were missing: null / NPE), `compareTo` (returned -1/0/1 instead of the char difference) | own buffer | 580p, q |
| `String.contentEquals(CS)` | length/charAt | 580r |
| `String.contains(CS)`, `String.join(..)` (both forms) | toString | 580s, t |
| `String.replace(CS,CS)` (the jrx engine's) | toString (kept) | 580d keeps it when 580c changes `I()` |
| `CharSequence.isEmpty/chars/codePoints` defaults (were `AbstractMethodError` for mod classes), static `CharSequence.compare` (returned 0) | length/charAt (compare: `compareTo` when both are the same Comparable class) | 580u |
| `Character.codePointAt/Before/Count/offsetByCodePoints(CS,..)`, Guava `Utf8` length (helper `Au`) | charAt | 580b |
| `Integer/Long.parse*(CS,int,int,int)` | charAt | 580i4 |
| Matcher input: `Pattern.matcher/matches/split/splitAsStream/splitWithDelimiters/asPredicate`, `Matcher.reset(CS)` (in the jrx engine registered last; the older regex code is overridden and left alone) | length/charAt | 580c |
| `Matcher.group(..)`, `Pattern.split`/`splitWithDelimiters`/`splitAsStream` pieces | `subSequence(a,b).toString()`, `toString()` when nothing matches | 580e, h5-h7, i1-i3 |
| `Matcher.replaceAll/replaceFirst` (String and Function forms) when nothing matches | `toString()` | 580f, g |
| `Matcher.toMatchResult()` / `results()` | `subSequence(minStart,maxEnd).toString()`, groups relative to minStart | 580h |
| `StringJoiner(<init>, add, setEmptyValue)` (gave `[object Object]`) | toString | 580i |
| `Collectors.joining()` (= `StringBuilder::append(CS)`) | length/charAt | 580j |
| `CharBuffer.wrap(CS[,s,e]).toString()` (already a live charAt view) | `subSequence(off+pos, off+lim).toString()` | 580j2, j3 |
| `Writer/PrintWriter/PrintStream/StringWriter.append(CS[,s,e])` | toString / subSequence | unchanged: they were already right. The StringBuilder cases were fixed by adding `subSequence` |

Null handling is unchanged everywhere, for example `append((CharSequence)null)` gives `"null"`. The probe checks that.

## 3. Probe and harness

- `tools\probe\S27Probe.java` (run `javac --release 21 -cp scratch\lucene-core-10.5.0.jar`, output in `scratch\s27probe.jar`). The inputs are String, StringBuilder, StringBuffer, CharBuffer (native); Lucene `CharsRef` and `CharsRef` with an offset (mod library); `Odd` (chars `xodd9z`, `toString()` = `T<xodd9z>`, `subSequence` returns a new Odd); `Odd2` (a subclass whose `charAt` upper-cases); `NoTs` (no `toString` override); an anonymous class; and a `java.lang.reflect.Proxy`. CharSequence is not a functional interface, so it has no lambda case. `Object.toString` hashes are replaced by `@H`.
- `tools\h580.js <translator> <bridge> main|bg <out>` loads the real translator and bridge into Node (`createRuntime` + `install`) and `loadJar`s Lucene core and the probe. It runs `S27Probe.probe()` compiled on the main thread, or on a real Java `Thread` stepped by `stepBackgroundThreads` (the interpreter). `tools\cmp.py`, `tools\cat.py` compare the output and group it by operation.
- Matrix (`logs\probe-matrix.txt`): base main/bg 284, 570 main/bg 284, **580 main/bg 0, 570+580 main/bg 0, built page main/bg 0**, mutation main/bg 169.
- `tools\h570-s27.js`: S26's Lucene harness with the bridge given by `S27_BRIDGE`. It produced the results in section 1.
- The built page's translator equals the b93-30 translator with 580 applied, except for the 18-character build cache tag (`wc-316e20ee7b` -> `wc-67edd4cc2b`). The bridge is byte-equal.
- The probe guards `group()` with `find()`. Separately from this item, Webcraft's jrx `Matcher` follows Java here. I did not check whether every no-match `group()` throws `IllegalStateException` as Java does, because that is outside the CharSequence paths.

## 4. Builds (B30's line + `S27\recipes`, `tools\build.ps1 -kind lithium|plain`)

| | lithium | plain |
|---|---|---|
| file | `S27\build\webcraft-v31-preview-b93-30-s27-lithium.html` | `S27\build\webcraft-v31-preview-b93-30-s27.html` |
| bytes | 134,733,295 | 134,733,295 |
| sha256 | `9BFDA2E66A754D7D547106B036EE8B66AE54314054F9E0B5CF5E1AE417505B77` | `E4F173D86EE5DF1DE9742E506815458239A35482FD620C263C6619DD32DADCC1` |
| ok / FAIL / skip | 301 / 0 / 1 (b93-30: 271 / 0 / 1) | 301 / 0 / 1 |
| fuzzy lines | 58 (same as b93-30) | 57 (same) |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| log | `S27\logs\build-lithium.log` (69 s) | `S27\logs\build-plain.log` (67 s) |

B30's `cmplog.py` against B30's logs, for both pages: the only differing lines are the 30 `ok S27-580* ... exact x1` lines, and every other ok/FAIL/skip line is text-equal. The pages do not contain 570. 580's anchors are also checked x1 on b93-30 + 570, so the next build can take both.

## 5. Mods affected (scan of the 140 jars + nested jars, `tools\scan.py`, `logs\scan.txt`, `logs\scan.json`)

The scan covers call sites of the paths in section 2 and classes implementing CharSequence. A site gave wrong text only when the object passed at run time was a defined CharSequence. Strings were always right.
- **SmartSearch (Lucene)**: wrong, and proven by the S26 `appendCS` line. Lucene appends and inserts `CharsRef`/`CharTermAttribute` into StringBuilders (`hunspell/ConvTable.applyMappings`, `SuggestibleEntryCache$SectionBuilder.add`), runs `Pattern.matcher(termAtt)`/`Matcher.reset(termAtt)` in `PatternKeywordMarkerFilter`, `PatternCaptureGroupTokenFilter`, `PatternReplaceFilter`, and calls `Character.codePointCount(CharSequence)`. 112 sites. Its own CharSequence classes include CharTermAttributeImpl, PackedTokenAttributeImpl and OpenStringBuilder.
- **PolyCompose (Compose UI text, used by PolyPlus/OneConfig screens)**: wrong. `AnnotatedString$Builder.append(AnnotatedString)` calls `StringBuilder.append(CharSequence)` / `append(CS,int,int)` with an `AnnotatedString`, which appended `androidx...AnnotatedString@hash`. It also has TextFieldCharSequence and PartialGapBuffer (text fields). 937 sites.
- **Likely wrong**: each jar below has call sites and defines CharSequence classes that can reach them: fabric-language-kotlin (`ArrayAsSequence`, 133 sites), polyplus (kotlinx `CharArrayBuilder`/`CharArraySequence`, 74), polytone (`StringAppender`, 69), optigui (commons-text `StrBuilder`/`TextStringBuilder`, 28), servercore (dazzleconf errors as CharSequence, `Pattern.split`, 23), and night-config `CharsWrapper` inside OneConfig (160 sites), Ixeris, asynclogger, c2me, cull-fewer-leaves, lambdabettergrass, lambdynamiclights, sciophobia and zconfig. WindowsPriorityBoost's `WString` is Windows-native and not used on the web.
- 63 more mods have such call sites but no CharSequence class of their own (list in `logs\scan.txt`). They were wrong only when another mod's CharSequence object reached them.
The data-flow check is a heuristic (a site counts as strong when its method also creates, casts, reads a field of, or returns a defined CharSequence type). Only SmartSearch is proven by a run.

## 6. Browser runs still to do (when tests may resume)

1. s27L cold start on the Lithium page, DevTools closed, paired with a b93-30-lithium cold start under the same load. Expect `[S27]` once per realm, 1 ResourceManager reload, 0 Resource reload failed, 0 Compose/WebGPU failed, and the lobby time unchanged (580 adds no work for Strings).
2. s27P cold start on the plain page, with the same checks.
3. In the lobby: OneConfig mod search (SmartSearch) results, and PolyPlus/OneConfig Compose text fields (type, select, paste) and labels. Look for no `@`-hash text in text and tooltips. Also check that YACL/cloth/Mod Menu config screens and night-config TOML files load and save the same values.
4. F5, settings kept after F5, Settings opens, and a server join with 5 minutes in the lobby (the standard checklist).
5. The next fold-in build should carry 570 + 580 together. The anchors are proven x1 on that base.

## 7. How to reproduce

```
cd S27
python tools\dump.py <b93-30 page> base                  (S27\src\base; deleted at the end, like S26)
python tools\mk580.py ; $env:MUT580='tostring'; python tools\mk580.py     (recipe + scratch\t580, mutation)
python tools\apply.py scratch\t570-580 <570.json> recipes\580-S27-charsequence-spec.json
javac --release 21 -cp scratch\lucene-core-10.5.0.jar -d tools\probe\out tools\probe\S27Probe.java ; jar cf scratch\s27probe.jar -C tools\probe\out .
java -cp scratch\lucene-core-10.5.0.jar;scratch\s27probe.jar S27Probe > scratch\ref-jvm.txt      (via cmd, UTF-8)
$env:ELECTRON_RUN_AS_NODE='1'; & "C:\Program Files\KiroCrew\KiroCrew.exe" tools\h580.js <translator> <bridge> main|bg <out>
python tools\cmp.py scratch\ref-jvm.txt <out>
python tools\scan.py logs\scan.json
powershell -File tools\build.ps1 -kind lithium|plain
```

Not checked: any browser run (JDK reference only; JJ online), the call counts of length()/charAt() (580 reads the whole range once, while Java may call `length()` twice; this matters only for a CharSequence with side effects), and the older, overridden Pattern/Matcher code (the dead `Y`/`Hu` registrations, left unchanged). Risk: 580 calls Java code (`length/charAt/subSequence/toString`) from natives for defined CharSequences, the way `ng()` already calls `toString()` in b93-30. On a background thread these run compiled at native depth, as `toString()` already did.
