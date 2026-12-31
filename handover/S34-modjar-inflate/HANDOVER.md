# S34: ModJarInspector inflates every nested jar twice; engine patch that removes the second pass (item it_d5185fcf)

Worker: kirocrew-worker, 2026-12-28 10:50-11:15 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S34-modjar-inflate`, `SRC` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-b93src` (ace3e3b + patch 190).
Offline only: no browser, no InitTest, no engine source build. `SRC` was not edited (only read, plus one `git apply --check`). Everything is in `D`.

## 1. Short answer

- **Waste found:** on every start, each mod jar goes through `ModJarInspector.inspect()` (from `WebMods.scanStorage`) and then `extractBlockstateProperties()` (from `WebMods.runJavaModsBatch` -> `WebModDynamicRegistry.recordBlockstatePropertiesFromJar`). Both inflate **every nested jar** (`META-INF/jars/*.jar`, `META-INF/jarjar/*.jar`) of the mod in full. The blockstate scan does it only to list each nested jar's entries and look for `assets/<ns>/blockstates/*.json`. **In the 140-jar pack it finds none at all.** All 140 jars give an empty blockstate map, and still the scan inflates 334 nested jars, 284.6 MB, every byte of which `inspect()` had already inflated.
- This matches S32's profile: `inspect` 1,202-1,253 ms and `extractBlockstatePropertiesRec` 1,187-1,270 ms of jzlib time. On the JVM the two phases also inflate nearly the same amount (282.8 MB and 284.6 MB, section 2).
- **Fix** (`D\S34-modjar-inflate.patch`): `inspect()` already has each top-level nested jar inflated and indexed. While it is there, it now also works out what the blockstate scan would do with that jar. If the scan would read nothing, `inspect()` records the jar under the mod's `byte[]` (by identity), together with the number of deeper nested jars the scan would count. `extractBlockstateProperties()` on the same array then adds that count instead of inflating the jar again. Any jar that is not proven gets inflated and scanned as before.
- **Result on the 140 real jars (JVM):** the blockstate phase goes from 346 entry reads to **0**. It had 334 inflates producing 284,623,171 bytes and 12 stored copies of 1,087,556 bytes. Total inflated bytes drop from 569,619,107 to 284,995,936 (-50.0%), and inflate calls from 1,188 to 854. Blockstate phase time: median **766 ms -> 14 ms**. The whole sequence: median 1,552 ms -> 745 ms.
- **Same results:** full dumps of every `ModInfo` field and every per-jar blockstate map are byte-identical, old vs new, on the 140 real jars and on 6 synthetic jars that do have blockstates. Three deliberately broken versions are all caught by the synthetic dump. The repo's own `scripts/test_mod_jar_inspector.py` passes on old and new (4 tests OK each).
- **Expected browser gain:** most of the 1.19-1.27 s of jzlib time under `extractBlockstatePropertiesRec` in pass 1. The 1.20-1.25 s under `inspect` stays (section 5). This is not measured in a browser yet (section 7).

## 2. Counts (instrumented copies, `D\logs\count-real-old.txt`, `count-real-new.txt`, `count-synth-*.txt`)

Method: `D\tools\instrument.py` adds one `Probe.hit(...)` call to `readLazyEntry` (before each DEFLATE inflate and each STORED copy). `D\tools\Probe.java` groups the calls by phase and caller. It also counts a "repeat" when the same compressed slice (same method, sizes and content hash) was already read earlier in the run, in any array. `D\tools\Run.java` runs WebMods' sequence on the jars sorted by name: `inspect(name, bytes)` for every jar (no `clearUnzipCache` between jars, as in `scanStorage(preloaded)`), then `extractBlockstateProperties(bytes, map)` for every jar on the same arrays, then `clearUnzipCache()`.

140 real jars (`C:\Users\JJ\Desktop\OneClient_Decompile\input_mods`, 140 files, 246.97 MB), **old** code:

| phase / caller | method | calls | compressed bytes | inflated bytes | repeats |
|---|---|---|---|---|---|
| inspect / `inspect` (top-level nested jars + metadata) | deflate | 485 | 107,398,871 | 282,828,510 | 44 |
| inspect / `inspectNestedJar` (deeper jars + metadata) | deflate | 362 | 1,804,181 | 2,166,304 | 79 |
| inspect / `inspectNestedJar` | stored | 38 | 1,111,322 | 1,111,322 | 0 |
| inspect / `countBuiltinDataPackEntries` | deflate | 7 | 811 | 1,122 | 0 |
| **blockstates / `extractBlockstatePropertiesRec`** | **deflate** | **334** | **109,035,149** | **284,623,171** | **334** |
| blockstates / `extractBlockstatePropertiesRec` | stored | 12 | 1,087,556 | 1,087,556 | 12 |
| total | deflate | 1,188 | | 569,619,107 | 457 calls / 290,918,792 bytes |

Every blockstate-phase read is a repeat, and none of them is a blockstate JSON (all 140 maps are `{}`). They are nested jars and the jars inside them. The largest are in smartsearch (78.2 MB and 40.9 MB), OneConfig (13.9 MB and 9.5 MB) and polycompose (13.1 MB and 9.1 MB). The full list of reads of 1 MB or more is the `big` lines in the count files.

**New** code, same jars: the inspect rows are unchanged (485 / 362 / 38 / 7). The blockstate rows are **gone (0 calls)**. Total deflate: 854 calls, 284,995,936 bytes. Repeats: 123 calls, 6,295,621 bytes, all inside `inspect` (section 5).

Synthetic jars, blockstate phase: old 340 inflates + 2 stored copies; new 16 inflates + 2 stored copies. The remaining 16 are the reads that must happen: blockstate JSONs, the jars that hold them, and jars past the cap that `inspect` did not inflate.

The instrumented old and new runs also write their dumps (`count-*-old.txt.dump`, `count-*-new.txt.dump`), and they are equal for both jar sets.

## 3. The patch

`D\S34-modjar-inflate.patch`, **sha256 `ED44AF4C8DE054C41A2D10AF47BB1A521B104D3ADE24139373C9E222CF342A7B`**, 8,089 bytes, 93 changed lines. It touches one file, `target_teavm_263/src/main/java/net/minecraft/client/web/mods/ModJarInspector.java` (base sha256 `7DA5182FE43A2B5761BEE0DC8D4EC0807EB9E5FC9066F61EB6FF39CFD6097FFD`, unchanged from ace3e3b). `git apply --check -v` in `SRC` (ace3e3b + 190) gives `Checking patch ... ModJarInspector.java...` with exit 0. The patch is generated by `D\tools\make_new.py` (every anchor is asserted x1), and the new file is `D\src\new\ModJarInspector.java`.

What changes:
1. `inspectNestedJar` returns `int` instead of `void`. Besides filling `stats` exactly as before, it returns what `extractBlockstatePropertiesRec` would do with the same bytes at the same depth:
   - `-1` when the scan might read something: an entry passes `mayBeBlockstateJson(p)`, or (at depth 1) a nested jar inside is past inspect's 128 cap or holds a blockstate path itself.
   - otherwise the number of nested-jar entries the scan would count (always 0 at depth 2, where the scan does not look into nested jars).
   - It returns `0` where the scan also returns at once: not a zip, or an index that is null or empty.
2. `mayBeBlockstateJson(p)` = `assets/` + `.json` + contains `/blockstates/`. This is a superset of the scan's own test (which requires `/blockstates/` right after the namespace), so a "reads nothing" verdict is never wrong.
3. `inspect()`: for each top-level nested jar it inflated, `scanCount >= 0` -> `rememberBlockstateFreeNestedJar(bytes, entry, scanCount)`. The record goes in a static `IdentityHashMap<byte[], Map<Integer, int[]>>`, keyed by the mod's array and the entry's local header offset. It stores {method, compSize, uncompSize, scanCount}.
4. `extractBlockstateProperties()` takes the record out (`remove`) and passes it to the depth-0 scan. At a nested jar inside the cap whose entry matches the record (offset, method and both sizes), it does `nestedCountRef[0] += scanCount` instead of inflating and recursing. Without a matching record nothing changes. Recursive calls pass `null`.
5. `clearUnzipCache()` also clears the map. `IdentityHashMap` and `HashMap` are new imports. `IdentityHashMap` is already used by engine code that TeaVM links (`Library.java`).

Why the results are exactly the same:
- The skipped recursion would read the same bytes: `readLazyEntry` is a pure function of (array, entry). Inside them it would find no path it reads, at depth 1 or 2, because the proof covers each depth-2 jar that `inspect` inflated, and anything unproven is `-1`. Its only other effect is `nestedCountRef[0]++` for each nested-jar entry. The patch adds exactly that count. This holds whether or not those children are past the 128 cap, because free children add nothing either way.
- Both walks use the same index for the same array (`indexZipSafe`) and the same root-prefix strip, and they visit the same set of nested-jar paths. In `inspect`, a `META-INF/jars/*.jar` path never falls into the `.class`, `assets/` or `data/` branches. In the scan, it never matches the `assets/*.json` branch.
- `inspect()` output is unchanged: the only new work in it is counting and calling the helpers.
- Assumption (the same one `cachedIndexSource` already makes): a mod's `byte[]` is not modified between `inspect` and the scan. In `WebMods.install()` / `reloadAllMods()` the array handed to `inspect` in `scanStorage(preloaded)` is the same object `activateEnabledMods` takes from `preloaded` and passes on to `runJavaModsBatch`, so the record is hit. Any other caller passes a fresh array, finds no record and inflates as before. `WebWorkerServer` (server worker) also runs `inspect` and then `recordBlockstatePropertiesFromJar` on the same `spec.mods` arrays, so it gets the same saving when it has 2 or more mods.
- Memory: the map holds references to mod arrays that `preloaded` / `spec.mods` already hold. Each record is taken out by the scan. Records of data/asset mods, which get no scan, live until `clearUnzipCache()` in the `finally` of `install()` / `reloadAllMods()` (and `scanStorage(null)`).

## 4. JVM proof

Setup: JDK 25.0.5 Temurin. Old = `SRC` file copied to `D\src\old`, new = `D\src\new`. Both are compiled with the same `D\tools\Run.java` and `D\tools\WebModDynamicRegistry.java` (a desktop stand-in, needed because the file references that class in its datapack code). The stand-in counts every call, and the dumps show `registry lookups 0`: nothing on this path reaches it.

**Equality** (`D\tools\prove.ps1`, output `D\logs\prove.txt`; dumps `D\logs\dump-real-*.txt`, `dump-synth-*.txt`; diffs `D\logs\diff-synth-*.txt`):

```
real old  sha256 97AED39B513459C835F08A043DAE9A152C6A6841636566632E8721F372A66909  bytes 127366
real new          97AED39B...66909  same=True  changed lines=0
real brokenAll    97AED39B...66909  same=True  changed lines=0
real brokenDeep   97AED39B...66909  same=True  changed lines=0
real brokenCount  97AED39B...66909  same=True  changed lines=0
synth old  sha256 FC4541AE1BB7E6E9547C16C40E9DEAE186058B93544BDE7A779BDBEC56CB993F  bytes 4261
synth new          FC4541AE...B993F  same=True   changed lines=0
synth brokenAll    AA238B5D...  same=False  changed lines=8
synth brokenDeep   CB8A18ED...  same=False  changed lines=4
synth brokenCount  41FCC6AC...  same=False  changed lines=2
```

- The dump covers each jar: all 23 instance fields of `ModInfo` (kind, id, name, version, loader, class/asset/data/nested counts, mixins, entrypoints, summary, depends, provides, embeddedIds, environment...) and the full blockstate map in insertion order.
- The real pack has no blockstates, so on it even a broken skip cannot change the output. That is why the synthetic set exists (`D\tools\mksynth.py`, jars in `D\synth`). It has top-level, nested, depth-2 and STORED nested blockstates, an odd `models/blockstates/` path, a root-prefixed jar, a non-zip nested entry, 130+ nested jars past the 128 cap, and two jars where nested jars counted inside skipped jars decide whether a later jar is past the cap (`s5-count`, `s6-count-under`).
- Broken versions (written by `make_new.py`):
  - `brokenAll` (no proof, skips every jar inspect saw): drops 3 maps.
  - `brokenDeep` (ignores what a depth-1 jar's own nested jars hold): loses `deep:c`.
  - `brokenCount` (skips without adding the count): reads `s5-count`'s `z-bs` past the cap.
  All three are caught.
- Repo test: `scripts/test_mod_jar_inspector.py`, run from scratch roots `D\rt-old` and `D\rt-new` (the test plus `WebMods.java` and that root's `ModJarInspector.java`): `Ran 4 tests ... OK` for both.

**Timing** (`D\logs\timing.txt`, summary `D\logs\timing-summary.txt`): 3 runs each, old and new alternating, 9 rounds per run. Rounds 0-1 are warm-up, so 21 rounds per side. Times are wall ms per full pass over the 140 jars:

| | inspect median | blockstates median | total median | total range |
|---|---|---|---|---|
| old | 779 | 766 | 1,552 | 1,360-1,677 |
| new | 728 | 14 | 745 | 684-983 |

The inspect phase does the same work in both (the counts are identical), so its 51 ms difference is noise. The blockstates phase falls by about 98%.

## 5. Not cut (other waste seen, with numbers)

- **inspect's own 282.8 MB** is first-time inflation: nested-jar class/asset/data counts and metadata need each nested jar's central directory, which sits at the end of the deflated stream. Nothing earlier in the same scan has it. An exact cut would need a saved inspect result per stored file. That is a WebMods change with its own key and invalidation rules, so it was not done.
- **A11's fold** (`WebMods.foldExtractedPacksIntoFirstLoad`, uncommitted in `SRC`, called from `WebMain` before the first resource load) runs `scanStorage(null)` and so a full `inspect()` of every jar, on arrays it then drops. `install()` then inspects every jar again. On these jars that is another 282.8 MB of inflation per start, outside S32's pass-1 window. Its own comment already names the upgrade (hand the scan to `install()`). That is a separate WebMods item.
- **Repeats inside inspect** (123 calls, 6.3 MB): the same library jar bundled in several mods (for example the 1.24 MB jar shared by waveycapes and skinlayers3d), and `pack.mcmeta` read twice in `inspectNestedJar`. Small, so left alone.

## 6. How to apply in the source build (when JJ is offline)

1. In `SRC` (ace3e3b + 190), check that `ModJarInspector.java` is unchanged: `git diff --quiet HEAD -- target_teavm_263/src/main/java/net/minecraft/client/web/mods/ModJarInspector.java` (exit 0), with sha256 `7DA5182F...7FFD`.
2. `git apply C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S34-modjar-inflate\S34-modjar-inflate.patch` (check its sha256 `ED44AF4C...2A7B` first). The new file must equal `D\src\new\ModJarInspector.java` (compare line endings normalised).
3. Optional quick check in `SRC`: `python scripts/test_mod_jar_inspector.py` (4 tests OK). This file is Webcraft's own, not a Mojang twin, so `patches/manifest.json` and `verify_patches_composition.py` are not involved (`patches\manifest.json` does not name it). Extraction output does not change, so `DATA_PACK_REVISION` / `ASSET_PACK_REVISION` stay as they are.
4. Run the source build as in `H\SRC3-b93-source-190\HANDOVER.md` section 3 (pre: sources/jar/compiler, link, modlink, prepare, site + make_offline; about 75 min and 14 GB peak), then splice the new engine into the current hybrid line the same way SRC3 section 10 did for b93-23. Only the engine wasm/classes chunks should change.
5. It can go in the same source build as other engine items. It only touches `ModJarInspector.java`.

## 7. Browser check for a tester (later, when tests may run)

1. Cold start with 140 jars on the source page with S34 and on the page before it, under matched PC load (check the locks folder first). Expect the same `[webmods] installed (N mod(s), ... Java translated ...)` line in both, 1 `Reloading ResourceManager`, 0 `Resource reload failed`, and the same `[webmods] Java mod translated offline (...)` lines (same count).
2. Profiler pair (Profiler domain only, as in S21 `run.ps1 -script prof`). Slice pass 1 with S32's `tools\slice.py` + `under.py "ModJarInspector.extractBlockstatePropertiesRec"`. Expect its 1,187-1,270 ms to fall to about 0-30 ms, and `Inflater.inflate` self time to fall from about 2.2 s to about 1.2 s. `inspect` (1.20-1.25 s) should stay the same.
3. Behaviour: if any mod in a test pack adds blocks, place one in a world or server and check that its block states work. Webcraft's dynamic block registry is fed by this scan. The 140-jar pack adds no blockstates, so step 1 is the main check there. Also join localhost:25599, stay 5 minutes, and check that Settings stay after F5.

## 8. Reproduce (in `D`)

```
python tools\make_new.py src\old\ModJarInspector.java src      # src\new + 3 broken variants
python tools\mksynth.py synth
python tools\instrument.py src\new\ModJarInspector.java src\newc\ModJarInspector.java   # and the same for old -> src\oldc
javac -nowarn -d build\<v> src\<v>\ModJarInspector.java tools\Run.java tools\WebModDynamicRegistry.java   (+ tools\Probe.java for oldc/newc)
powershell -File tools\prove.ps1
java -Xmx6g -cp build\oldc net.minecraft.client.web.mods.Run count <mods> logs\count-real-old.txt   (newc -> count-real-new.txt; synth likewise)
java -Xmx6g -cp build\old  net.minecraft.client.web.mods.Run time  <mods> 9                        (and build\new)
```

Not checked: no browser run and no source build, so the page-level gain and TeaVM's link of the new code are unverified. The JVM equality covers the 140 real jars plus synthetic cases, not every jar shape that could exist. Risk: if a later change starts modifying a mod's `byte[]` between `inspect` and the blockstate scan, the record would be stale. `cachedIndexSource` would already be wrong in that case.
