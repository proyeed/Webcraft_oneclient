# S33: mixin/ASM class setup at cold start, ranked, and recipe 633 (item it_5fb985ff)

Worker: kirocrew-worker, 2026-12-28, 10:48 AM to about 11:20 AM PST. `S` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S33-mixin-setup`, `H` = `...\webcraft-goal\handover`.
Offline only: no browser of any kind, no CDP, no new profile, no InitTest. Everything was written in `S`. S32's and INJ1's files were not touched. `H\INJ2-lithium-brain\harness\mixinrt.jar` was only read and copied to `S\probe\`. Nothing went to the Desktop. No mixin or injector is skipped, dropped, reordered or changed, and no class byte changes.

## 1. Short answer

- **The window is flat.** The S21 profile's mixin/ASM task (26.1 s, 7.3-33.4 s after Chrome start) splits as 38% compiled Mixin/ASM/mod code and 62% Webcraft-side work. The Webcraft side is spread over hundreds of functions. The largest single translator function has 0.58 s of self time (`ae`, class-file UTF-8 decode, which already has a cache).
- **The biggest piece that can be cut exactly** is the translator's `java.lang.String.replace(char,char)` intrinsic: **511 ms self** in the window (516 ms over the whole start). Of that, 436 ms comes from one compiled method whose only callees are `Class.getName()` and this intrinsic, which matches ASM's `Type.getInternalName(Class)` (`getName().replace('.', '/')`). It runs `t.split(a).join(b)` on every call, about 260-440 ns per call on class names.
- **Recipe 633** (`S\recipes\633-S33-string-replace-cc-memo.json`, sha256 `055CE5669DFE25DF470932245017841ACE87A4B674D2AA4E8F48583719BAAE34`, 1,005 bytes) remembers the result per string and char pair, and uses `replaceAll` instead of `split/join` on a miss. On the hot pattern (3,000 class names x 300) it takes 14-17 ms where the old code takes 289-417 ms. On 3.35 M mostly distinct strings it is neutral (953-1,395 ms new vs 1,070-1,228 ms old).
- **Expected saving:** about 0.45 s of the 0.51 s profiled, so about **0.35-0.4 s unprofiled** per cold start, and the same on a warm start (both run this code). That is about 1.5-2% of the window. It needs a browser run to confirm (section 7).
- **Exactness:** in the real b93-32 translator running the page's own ASM (`mixinrt.jar`) under Node, on 6,000 real class files from JJ's 122 mod jars, the old and new translators give output **byte-equal to the desktop JVM** (6,002 lines, same sha256). Both mutants differ on 6,000 of 6,000 lines. A direct test of the intrinsic text over 3,352,978 calls gives 0 differences, and 3 mutants are caught (section 4).
- **No larger exact cut exists inside this window today** (section 3). A cross-start weave cache keyed by hashes of all inputs already exists (S14's v16 record). That cache is why F5 is about 7 s cheaper. It cannot help a truly cold start, because storage is empty then.

## 2. The window, ranked (S21 profile `H\S21-b93-startup-profile\logs\s21prof1.cpuprofile`, b93-27-lithium)

The window is 7.3-33.4 s after Chrome start. That is S21's `[S15] long browser task: at least 26.1 s from 6.9 s after page open`, with page open about 0.4 s after Chrome start and the profiler starting at 1.8 s. The run's own lines: `client mixin timing: setup=6138ms prepare=8ms apply=17984ms (reused 0/1402)`, and `[S14] ... live Mixin transforms 1737 class(es) in 17080 ms, ... defining classes and the rest 904 ms`. Tools: `S\tools\slice.py`, `callers.py`, `rank.py`. Outputs: `S\logs\slice-mix.txt`, `slice-setup.txt`, `slice-apply.txt`, `rank-mix.txt`.

Self time by kind (`rank-mix.txt`, 26,100 ms sampled):

| rank | ms | % | kind |
|---|---|---|---|
| 1 | 10,012 | 38.4 | compiled Mixin / ASM / MixinExtras / mod plugin code (`jvm__` scripts): the weave itself |
| 2 | 5,896 | 22.6 | other translator runtime, a long tail (the largest are ASM `putUTF8` port 166, field-get IC 137, `ve` 117, iterator `next` 97 ms) |
| 3 | 1,963 | 7.5 | inline caches and virtual dispatch (`icVirt*`, `icInstanceOf`, `icCheckCast`, `Pa`, `Da`, `stepFirst` ...) |
| 4 | 1,418 | 5.4 | class/method lookup (`resolveClassName` 385, `_getCompiledOrNativeMethod` 163, `_isAssignableFrom` 133, `_resolveClassNoInit` 126, `_lookupMethodHierarchy` 124, `getClassObj` 250 ...) |
| 5 | 1,410 | 5.4 | class-file decode and parse (`ae` 582, `cn` 354, `k` 145, class pack 169, `decode` 161) |
| 6 | 1,214 | 4.7 | bridge (s20) |
| 7 | 715 | 2.7 | native HashMap/HashSet tables (`Dt` 339 via `ins`/`sadd`/`tableSet`, `Bt` 111) |
| 8 | 655 | 2.5 | array allocation |
| 9 | 579 | 2.2 | lambda / invoke wrappers |
| 10 | 556 | 2.1 | compiling methods to JS (`jn` 401 self, 576 inclusive) |
| 11 | **511** | **2.0** | **`String.replace(char,char)` intrinsic (recipe 633)** |
| 12 | 414 | 1.6 | GC |
| 13 | 353 | 1.4 | `String.hashCode` (`lh`, already has a 65,536-slot cache) |

By phase: setup (`qe`, Mixin start and config registration) is 5,031 ms inclusive, of which 2,881 ms is translator, 1,605 ms compiled and 313 ms bridge. Apply (`ye`) is 18,173 ms inclusive, of which 8,660 ms is translator, 8,186 ms compiled and 1,138 ms bridge. `defineClass` is 2,917 ms of apply. Top self times in apply: intrinsic 351, `lh` 310, `resolveClassName` 270, bridge `c` 264, `Dt` 240, `icVirt0` 225 ms.

The brief's three named items, measured inside this window (S21's figures were for the whole start):
- `jn` (method compile): 401 ms self, 576 ms inclusive. Both cold and warm starts pay it. S14 F6 explains why caching generated JS cannot be shown exact offline.
- `resolveClassName`: 385 ms self. It is a cache hit on nearly every call (S21 diag 598: 101,962 misses in 143 M calls). Callers are spread across about 10 sites, so no single site is worth a cache.
- `ae`/`cn`: 582 + 354 ms self. `ae` already has a 16,384-slot decoded-string cache, and the ASM `readUTF8` port already stores results in `constantUtf8Values`. This is the translator parsing each woven class it defines, which has to happen.

The `[S15]` "time by looping method" list (ClassReader.<init> 4.5 s, getMaxLineNumber 3.8 s, encodeUtf8 3.5 s ...) attributes time to whichever method was looping when the loop check fired. That is Mixin/ASM's own code, row 1 above.

## 3. Why F5 is about 7 s cheaper, and why no hash-keyed reuse helps a cold start

`H\T29-b93-29-test\logs\t29L.console.log`:

| | cold (lines 909-911, 948) | after F5 (lines 7779-7781, 7819) |
|---|---|---|
| `[mods] client N ms` | 25,710 | 18,264 (-7.4 s) |
| setup | 5,024 ms | 4,803 ms (the same work: Mixin runs live because 79 configs have a plugin) |
| apply | 14,862 ms | 8,535 ms (-6.3 s) |
| live Mixin transforms | 1,737 classes in 13,931 ms | 746 classes in 7,893 ms |
| served from cache | 0 | **991** (`reused 1064/1402`) |
| re-woven though cached | | 338: plugin pre/postApply 326, dropped/unmatched configs 15, not cacheable 3 |

So the warm start reuses S14's existing per-class weave cache (IndexedDB `minecraft_web263_mxcache`, record `<tag>-v16`). It is keyed by SHA-256 of every jar (`name:size:sha256`), the engine tables and classes and the mixin pack digest, translator + bridge + `__webcraftVersion`, and the build cache tag (S14 section 3). The remaining 0.9-1.1 s comes from the parts before Mixin.

What is left that a cache could reach:
- **A cold start (empty storage) has nothing stored, so no hash-keyed reuse can cut it.** Shipping a weave inside the page would only work for one fixed mod set, and the jars come from the user at runtime.
- The first start of each **new preview** is cold even on JJ's PC, because the key includes the cache tag (hash of all recipes). Recipe 633 also changes the tag (`wc-e51dac118c` -> `wc-3166c22be7`). S14's F1 (tag from `jvm:*` recipes and ports only) covers this, and it is a build-tool change outside this item.
- Mixin setup and the 326 plugin-forced re-weaves must run live (S14 F2 and F4).

## 4. Recipe 633 and equality

Generator: `S\tools\mk633.py` (it asserts the anchor x1 in both b93-32 dumps and that the new names are unused). It has one entry, target `jvm:js_translator.js`, id `S33-633-string-replace-cc-memo`.

Old (the anchor, in the string intrinsic table):
```js
"replace(CC)Ljava/lang/String;":function(e){return function(e,t,a,n){a=String.fromCharCode(a);return t.indexOf(a)<0?t:t.split(a).join(String.fromCharCode(n))}}
```
New:
```js
"replace(CC)Ljava/lang/String;":function(e){let S33m=(<log once>,globalThis.__s33rm||(globalThis.__s33rm=new Map));return function(e,t,a,n){
 var S33k=(65535&a)<<16|65535&n,S33s="string"==typeof t&&t.length<=256,S33c=S33s?S33m.get(t):void 0;
 if(void 0!==S33c&&S33c.k===S33k)return S33c.v;a=String.fromCharCode(a);if(t.indexOf(a)<0)return t;
 var S33v="string"==typeof t?t.replaceAll(a,String.fromCharCode(n)):t.split(a).join(String.fromCharCode(n));
 return S33s&&(32768<=S33m.size&&S33m.clear(),S33m.set(t,{k:S33k,v:S33v})),S33v}}
```
Console, once per page and once per worker: `[S33] String.replace(char,char): results are remembered per string and char pair (strings up to 256 chars, 32768 entries per page or worker)`.

Why every answer is the same:
- The old result depends only on the string value `t` and the two code units `ToUint16(a)` and `ToUint16(n)`. `x & 65535` equals `ToUint16(x)` for every Number, so `S33k` names exactly that pair. A hit returns the value computed earlier for the same string and the same pair.
- On a miss, a string without `a` is returned unchanged, as before. Otherwise `replaceAll` with a one-code-unit search string replaces the same non-overlapping occurrences, left to right, as `split/join`. A one-char replacement cannot form a `$` pattern (a lone `$` is literal). A non-string receiver keeps `split/join`.
- JS strings have no identity, so a stored string cannot be told apart from a freshly built equal one. Java `==` on strings is `===` on values in both versions.
- Clearing the map at 32,768 entries only causes misses. Only changed results of strings up to 256 chars are stored, which bounds memory to a few MB per realm.

**Equality in the real translator** (`S\tools\h633.js`, `runall.ps1`, `cmp.py`; probe `S\probe\S33Probe.java`, reference `S33Ref.java`):
- Inputs are 6,000 real class files from `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods` (122 jars and nested jars, 23,298,408 bytes, list in `S\logs\corpus.txt`).
- For each class, the probe runs inside the b93-32 translator (`B32\src\b32L` dump), with the page's own ASM from `mixinrt.jar` (sha256 `3FF6B484...0C09`). It does what `WebMixin.apply` does around Mixin: ClassReader with EXPAND_FRAMES, then ClassNode, then ClassWriter with COMPUTE_MAXS, then `toByteArray`, and hashes the written bytes.
- It also runs `String.replace(char,char)` over every name and descriptor in the class, for 8 pairs, each pair and its inverse, plus `Type.getInternalName`/`getDescriptor`. Every pass is done twice, so the second one is all memo hits.
- Harness setup: no bridge, and the translator's 7 fallback-only ASM stand-ins are removed so the real ASM runs. With the stand-ins, ClassReader read no code (`i0`), and no line matched the JVM.

| run | lines | ERR | sha256 (first 16) | lines differing from the JVM reference |
|---|---|---|---|---|
| desktop JVM (`eq-ref.txt`) | 6,002 | 0 | `4af3b9d07e10e6bc` | - |
| b93-32 translator, old (`eq-old.txt`) | 6,002 | 0 | `4af3b9d07e10e6bc` | **0** |
| + recipe 633 (`eq-new.txt`) | 6,002 | 0 | `4af3b9d07e10e6bc` | **0** |
| mutant mutK, pair check removed | 6,002 | 0 | `e8e3b2fae1534cf7` | **6,000: caught** |
| mutant mutV, a hit returns the input | 6,002 | 0 | `8efbdc9c2b7461a8` | **6,000: caught** |
| built lithium page's translator (`src\s33L`), 200 classes | 202 | 0 | = old | 0. `[S33]` logged once, memo held 17,810 entries, 478,224 replace calls |

The written-bytes hash column is the same in every run, mutants included: ASM's writer does not call `replace`. The replace-results column catches the mutants.

**Direct test of the intrinsic text** (`S\tools\t633.js`, output `S\logs\t633.txt`):
- Inputs: all 98,617 distinct CONSTANT_Utf8 strings of the corpus plus 14 edge cases (empty, 256/257 chars, surrogates, `\0`, `$`). Each runs with 12 char pairs, including a lone surrogate, `65536+47`, `-46` and `65536+46`, in 3 orders, twice: 3,352,978 calls.
- Result: `new_vs_old 0`, `cap64_vs_old 0` (cap set to 64 to exercise clears). Mutants: `mutK 1,377,626`, `mutV 40,583`, `mutR 466,552` (`replace` instead of `replaceAll`). A non-string receiver gives the same result in both versions.

## 5. Builds (b93-32 line + 633 last; `S\tools\build.ps1`, check builds only)

| | lithium | plain |
|---|---|---|
| file | `S\build\webcraft-v31-preview-b93-32-s33-lithium.html` | `S\build\webcraft-v31-preview-b93-32-s33.html` |
| bytes | 134,739,635 | 134,739,635 |
| sha256 | `EBA5F0BA9FF9818D366188F339232A2A9ECF4C6FD0A55C354EFCD6BB132E53A5` | `ABF8A333FF02ACE505B06C0EA0FC60D19DDFB4F7DB1A8EDA1A47184B7A770B72` |
| recipes | 311 ok / 0 FAIL / 1 skip (b93-32: 310/0/1; the skip is the known `S1-023`) | same |
| 633 | `ok S33-633-string-replace-cc-memo jvm:js_translator.js exact x1` | same |
| syntax | `syntax check: ok 11 scripts`; `node --check` exit 0 on the translator and bridge (`S\logs\nodecheck.txt`) | same |
| vs b93-32 (`B32\tools\cmplog.py`, `pagediff.py`; `S\logs\pagediff-*.txt`) | only new log line is 633's. Only `js_translator` differs; b93-32's translator + 633 == the built one after cache-tag normalisation; bridge byte-equal | same |

## 6. Timing (offline, raw)

- Node micro-benchmark (`S\logs\bench_rep.txt`, dotted class names, 3 M calls), ns per call: split/join 258-443 on a reused string and 260-287 on a fresh one; replaceAll 123-151 and 131-148; memo 17-25 and 97-117.
- `t633.js`, hot case (3,000 class names x 300 = 900,000 calls): old 289.3 / 417.4 / 408.6 ms, new 16.5 / 14.1 / 14.3 ms.
- `t633.js`, 6.7 M calls over the mostly distinct corpus: old 1,227.7 / 1,122.7 / 1,070.0 ms, new 1,075.7 / 1,394.8 / 952.9 ms (neutral within noise).
- Page estimate: the profile's 511 ms becomes about 30-60 ms if the hot caller's hit rate is like the hot case. That is about 0.45 s profiled, or about 0.35-0.4 s without a profiler, on both cold and warm starts. This is an estimate and is not measured in a browser.

## 7. Browser check for a tester (when JJ is offline)

1. Check the sha256 of both pages against section 5.
2. Lithium: cold starts (empty storage) of `b93-32-lithium` (before) and `b93-32-s33-lithium` (after), in alternating pairs under the same PC load, at least 3 each, DevTools closed. Record `[mods] client N ms: started with ...`, `client mixin timing: setup=.. apply=..`, `[S14] client compile split` and the `[S15]` 26 s task. Expect apply to be lower by about 0.3-0.4 s. That is inside run-to-run noise (8-9 s spread in S22), so a single pair proves nothing.
3. Better: one Profiler-only CPU profile of each, then compare the self time of the `replace(CC)` closure (old: `(anon)` at the intrinsic table, about 0.5 s; new: under 0.06 s) and the window total.
4. Console on each after page: `[S33] String.replace(char,char) ...` once on the page and once as `[worker]`. The same `mixins left out 1, dormant hooks 30`, `reused 0/1402` cold, the same Critical injection lines as b93-32, 1 `Reloading ResourceManager`, 0 `Resource reload failed`, 0 `Compose scene ... failed`.
5. F5 on the after page: `[S14] compile cache hit` with about 991-1064 classes reused, and settings kept.
6. Plain page: one cold start and lobby, with the same Console checks.

## 8. Files

`S\recipes\633-S33-string-replace-cc-memo.json` (the recipe, also copied to `S\r633\` for the build line). `S\tools\`: `mk633.py`, `variants.py`, `h633.js`, `runall.ps1`, `cmp.py`, `t633.js`, `bench_rep.js`, `corpus.py`, `slice.py`, `callers.py`, `rank.py`, `at.py`, `grep.py`, `findrep.py`, `build.ps1`. `S\probe\`: `S33Probe.java`, `S33Ref.java`, `s33probe.jar`, `mixinrt.jar` (copy of INJ2's). `S\logs\`: all outputs named above. `S\scratch\` holds translator variants (about 17 MB each) and `S\src\` holds the dumps of the built pages. Both can be deleted.

Not checked: any browser run (JJ online), so the page-level saving is an estimate. The harness proves ASM read/write and `replace` equality, not a full Mixin weave in the translator; the full weave's bytes depend on `replace` only through its string values, and those values are proven equal. Risk: per-realm memo memory, bounded at 32,768 entries of 256 chars or less.
