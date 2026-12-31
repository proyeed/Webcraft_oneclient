# S32: resource reload pass 1, where its time goes, and recipe 620 (item it_823045a4)

Worker: kirocrew-worker, 2026-12-28 from 10:33 AM PST. `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S32-resource-pass1`, `H` = `...\webcraft-goal\handover`, `S21` = `H\S21-b93-startup-profile`.
Offline only. JJ is online, so no browser of any kind was started, no new profile was recorded, and InitTest was not run. Everything was written in `D`. Nothing went to the Desktop. No mod or Minecraft work is skipped, delayed, cached away or reordered, and what is loaded does not change.

## 1. Short answer

- **Window:** pass 1 is the `[S15]` long task `28.5 s from 44.6 s after page open` in `S21\logs\s21prof1.cpuprofile` (b93-27-lithium), which is 45.0-73.5 s after Chrome start. I named the wasm frames through the engine's own symbol map (`webcraft-b93src\build\mod-engine\classes263m.wasm.funcmap`) and the link's `.teadbg` line table (`D\tools\Names.java`). 2,247 of the 3,047 mapped wasm functions got a Java name. The profiled module is that exact file: the code offsets match.
- **Split (section 2):** Webcraft's own runtime is **about 60%** of the window. The translator runtime is 38%, Webcraft/TeaVM/JDK code compiled into the engine 22%, the wasm<->JS boundary 6% and the bridge 3%. Minecraft's and the libraries' own code compiled into the engine is 13%, and compiled mod code is 12%.
- **Biggest single Webcraft piece: `java.util.zip.Inflater.inflate` (jzlib in the engine), 2,206 ms self (7.7%).** All of it comes from Webcraft's `ModJarInspector.readLazyEntry` in the last 4 s of the window (`ModJarInspector.inspect` 1.25 s, `extractBlockstatePropertiesRec` 1.27 s). It is Java compiled into the wasm engine. No page recipe can reach it, because recipes edit the page's JS text, and neither `ModJarInspector` nor `Inflater` is an engine-hooked method (`engine-table.json`). Cutting it needs an engine source change and a source build (75 min and about 14 GB on this PC, per `H\SRC3-b93-source-190\HANDOVER.md` section 3). That is not offline-recipe work, so it is **not cut here**. Section 6 gives the numbers for a later item.
- **Biggest Webcraft piece a recipe can reach: the hooked-method wrapper `r`** (one closure per engine-hooked game method). In the pass-1 window its self time was 1,816 ms in `s21prof1` and **1,177 ms in `s21prof2`**, which already includes S21's recipe 540 (b93-32 has 540).
- **Recipe 620** (`D\recipes\620-S32-hook-listener-gen.json`) removes the wrapper's two `Map.get` calls per call for its before/after listener lists. Each wrapper keeps the list it got. It looks again only when a new listener key has been added since its last look. The results are the same object identities, proven both statically (scope-exact, section 4a) and dynamically (section 4b). A deliberately broken version was caught 3/3.
- **Expected gain:** at most the wrapper's own time. Micro-benchmark: 55.9-59.6 ns down to 28.4-29.5 ns per call (-26 to -31 ns). Pass 1 has about 48 M wrapper calls (estimate in section 5). The benchmark product (about 1.3-1.5 s) is larger than the wrapper's whole 1,177 ms profiled self time, so the benchmark overstates the gain. A realistic range is **about 0.5-0.9 s of main-thread CPU in pass 1, and about twice that over the whole start** (the wrapper runs about 91.5 M times to the lobby). This is unmeasured in a browser; section 7 lists the check to run.

## 2. Ranked pass-1 window (s21prof1, 45.0-73.5 s after Chrome start, 28,500 ms sampled, 0 ms idle)

Groups (`D\logs\u-all.txt`, tool `D\tools\under.py`; wasm frames named through funcmap + teadbg):

| group | ms | % | whose work |
|---|---|---|---|
| translator runtime (s19) | 10,840 | 38.0 | Webcraft |
| wasm: Minecraft + library code (fastutil, DFU, Guava...) | 3,798 | 13.3 | Minecraft / libraries |
| compiled mod code (`jvm__` scripts) | 3,464 | 12.2 | mods |
| wasm: JDK classes (`java.*`, mostly `Inflater`) | 2,840 | 10.0 | Webcraft (TeaVM classlib) |
| wasm: `net.minecraft.client.web.*` (engine glue `H.js`, `T*` thunks, `WebMods`, `ModJarInspector`) | 2,298 | 8.1 | Webcraft |
| wasm<->JS boundary | 1,724 | 6.0 | Webcraft |
| wasm: unnamed (functions wasm-opt made) | 1,140 | 4.0 | mostly runtime |
| bridge (s20) | 846 | 3.0 | Webcraft |
| other / GC / TeaVM runtime | 1,551 | 5.4 | |

Timeline (`D\logs\pass1.timeline.txt`, seconds after Chrome start; page open = Chrome start + 0.4 s):

| s | phase |
|---|---|
| 45-49 | `Minecraft.<init>` before the reload: translator class setup (`_ensureInitialized` 1.7 s, `compileMethod` 0.7 s, `Options.<init>` 0.6 s) |
| 49-50 | `PackRepository.reload` |
| 50-55 | `SpriteLoader` / atlas sources / `ModelManager` |
| 56-62 | `BlockStateModelLoader` (6.2 s in all) |
| 62-67 | `FontManager.finalizeProviderLoading`, Quick Pack's `fastFinalizeProviderLoading` (5.3 s in all) |
| 67-69 | `SpriteLoader` (rest) |
| 69-73.5 | `WebMods.activateEnabledMods` -> `ModJarInspector.inspect` + `extractBlockstatePropertiesRec` (Webcraft's own jar inspection, the whole of the Inflater time) |

Top self time, named (`D\logs\pass1.rank.txt`; `D\logs\pass1p2` is the same window in `s21prof2`, the 540 page):

| s21prof1 ms | s21prof2 ms | function | whose |
|---|---|---|---|
| 2,206 | 2,159 | `java.util.zip.Inflater.inflate` (jzlib, inlined) | Webcraft engine (classlib) |
| 1,816 | **1,177** | `r`, the hooked-method wrapper (s19) | Webcraft translator: **620 targets this** |
| 1,192 | 1,140 | `wasm-to-js` | boundary |
| 716 | 756 | `jn`, method compiler | Webcraft translator |
| 682 | 640 | `Sa`, background-thread interpreter | Webcraft translator |
| 612 | 632 | GC | |
| 604 + 595 + 276 + 155 | 608 + 619 + 305 + ... | `IntOpenHashSet.add / rehash / iterator / contains` | fastutil, in FontManager (Minecraft / Quick Pack's own work) |
| 492 | 492 | `gt`, the putfield inline cache | Webcraft translator |
| 428 | 440 | `net.minecraft.client.web.engine.H.js` | engine glue |
| 418 | 414 | `resolveClassName` | Webcraft translator |
| 345 | 322 | `engine.T43.t_S_I_0` (engine call thunk) | engine glue |
| 309 | 329 | `BlockStateModelDispatcher$SimpleModelSelectors.lambda$instantiate$0` | Minecraft |
| 295 | 312 | `CodepointMap.forEach` | Minecraft |
| 310 | 308 | `We`, engine-to-JS value adapter | Webcraft translator |
| 213 | 216 | `Po`, the translator's JS DEFLATE | Webcraft translator |

Inside the big phases (`D\logs\u-font.txt`, `D\logs\u-bsml.txt`):
- **FontManager (5,319 ms):** 2,103 ms is Minecraft/fastutil code (IntOpenHashSet, CodepointMap, UnihexProvider), 1,324 ms is the translator (634 ms of it is `Sa` stepping background threads during the loop checks), 532 ms is Quick Pack's compiled code, and 716 ms is engine glue. The fastutil work is the mod's and Minecraft's own work, so it was left alone.
- **BlockStateModelLoader (6,199 ms):** 2,266 ms translator (wrapper `r` 523, `We` 243, `resolveClassName` 237, `icCheckCast` 198), 1,140 ms mod code, 917 ms Minecraft code, 533 ms boundary.

## 3. Recipe 620

`D\recipes\620-S32-hook-listener-gen.json`, **sha256 `D5BA054572654455B05F69C349BDBCE2B204A46456AE5227167768930811FCF2`**, 1,509 bytes. Generator `D\tools\mk620.py`. It asserts each anchor x1 and each new name x0 in both b93-32 dumps (`H\B32-b93-32-build\src\b32L` and `b32P`). All 5 entries target `jvm:js_translator.js`, which both pages and both realms share.

| id | anchor -> replacement |
|---|---|
| `S32-620a-gen-vars` | `let tn=new Map,an=new Map;` -> `...,S32tg=0,S32ag=0;` (one counter per map) |
| `S32-620b-after-set` | in `nn` (= `postWatch`): `r||(r=[],an.set(n,r))` -> `r||(r=[],an.set(n,r),S32ag++)` |
| `S32-620c-before-set` | in `preWatch`: `r||(r=[],tn.set(n,r))` -> `r||(r=[],tn.set(n,r),S32tg++)` |
| `S32-620d-wrapper-slots` | wrapper's `let` list: adds `S32l` (with the log-once line), `S32lv=-1`, `S32s`, `S32sv=-1` |
| `S32-620e-wrapper-lookup` | `l=0<tn.size?tn.get(f):void 0,s=0<an.size?an.get(f):void 0` -> `l=void 0!==S32l?S32l:S32lv===S32tg?void 0:(S32lv=S32tg,S32l=tn.get(f))`, the same for `s` with `an`/`S32ag` |

Log line, once per realm: `[S32] hooked-method wrapper: before/after listener lists are looked up again only after a new listener key is added`.

## 4. Why every answer is the same

### 4a. Static, scope-exact (`D\tools\refs.js`: acorn + eslint-scope; outputs `D\logs\refs-b32L.txt`, `refs-620.txt`, `refs-620-slots.txt`, `refs-620-f.txt`)
- In b93-32, `tn` and `an` each have exactly 7 references. They are read in the wrapper and in `compile` (`.size`, `.get`), and written only by `preWatch` (`tn.set`) and `nn`/`postWatch` (`an.set`). There is no `delete`, no `clear`, no reassignment, and no escape: neither map is passed or returned anywhere.
- Each `.set` runs only when `get` returned nothing (`r||(r=[],X.set(n,r))`). Later watchers are pushed into the same array. So once a key is present, `X.get(key)` returns the same array object for the rest of the session, and an absent key can become present only through those two `.set` calls.
- The wrapper's key `f` is written once, at its declaration (`refs-620-f.txt`: 1 WRITE, 5 reads).
- After 620, `S32tg`/`S32ag` are written only at their declaration and right after each `.set`. `S32l`/`S32lv`/`S32s`/`S32sv` are used only inside the wrapper (`refs-620-slots.txt`).
- So: a stored present value equals `X.get(f)` (the same object). An absent value with the counter unchanged means no key was added since the last look, so the key is still absent. A changed counter triggers the old lookup. `0<X.size?X.get(f):void 0` and `X.get(f)` give the same answer, because an empty Map returns `undefined`.
- `compile` keeps its old lookups: it runs once per compiled method, not per call.

### 4b. Dynamic (`D\tools\test620.js`, output `D\logs\test620.txt`)
The test is built from the recipe's own anchor texts (old) and replacement texts (new). Two worlds get the same random sequence of `preWatch` / `postWatch` additions and wrapper calls: 300 keys, 600 wrappers (2 per key) and 200,000 operations per seed. At every call, `l` and `s` must be the very object that world's `tn.get(f)` / `an.get(f)` returns, and must have the same presence and contents in both worlds.
```
recipe seeds 1,2,3,42,620: calls 199,251 / 199,217 / 199,197 / 199,173 / 199,191, adds 749-827, present checks 164,475-184,882, diffs 0
broken noBump      (no S32tg++ after tn.set):          diffs 80,888  first at op 1674 net/minecraft/c0.m28(I)V old ["L891"] new absent
broken cacheAbsent (absent cached forever):           diffs 80,888
broken swap        (an lookup reads tn):               diffs 125,479
recipe diffs 0 broken variants caught 3/3
```

### 4c. Real pack files
620 does not touch resource data. It changes only how the wrapper finds its listener arrays, and it hands every listener the same arguments as before. Bytes, textures, glyphs and resource lists come from code the recipe does not change. For that reason the equality proof is on the listener lookups (4a and 4b) and not on pack output. The browser check in section 7 covers the real watchers. They are Webcraft's compat watchers on block/item constructors (`compat_item`, `compat_blockitem`), Codec `<clinit>` watchers, `Minecraft.runTick`, and registry-load watchers, all registered with `E._engine.preWatch`/`postWatch`.

## 5. Timing (offline)

`D\tools\bench620.js` (output `D\logs\bench620.txt`) uses the wrapper's shape, with the old and new lookup texts taken from the recipe. It runs 4,000 wrappers called through one megamorphic site, with tn holding 12 keys and an holding 5 (S21's diag 598 counts), plus 10 wrappers with a live before-listener. Each round is 20 M calls, 7 rounds, and the old and new runs alternate. Both give the same checksum and the same listener hit count (353,323).

| run | old ns/call (median) | new ns/call (median) | delta |
|---|---|---|---|
| 1 | 59.62 (56.92-66.99) | 28.43 (23.76-30.11) | -31.2 |
| 2 | 55.92 (54.98-68.64) | 29.52 (23.17-36.75) | -26.4 |

Wrapper calls in pass 1: S21's diag 598 counted 87.5-91.5 M calls to the lobby. Pass 1's share of the wrapper's self time in s21prof1 is 1,816 / 3,475 = 52%, so pass 1 has about 46-48 M calls. Delta x calls comes to 1.2-1.5 s, which is more than the wrapper's whole pass-1 self time in s21prof2 (1,177 ms profiled, about 0.9 s unprofiled). The benchmark therefore overstates the gain, and the true gain is capped by that self time. My estimate is 0.5-0.9 s of main-thread CPU in pass 1, and about the same again over the rest of the start. Like S21's 540, this is under the 5 s run-to-run noise of a single cold start. Only a profiler pair can measure it.

## 6. Not cut, with numbers

- **Inflater (2,159-2,206 ms self, 2,281-2,307 ms inclusive)**: Webcraft's `ModJarInspector.readLazyEntry` (`target_teavm_263\src\main\java\net\minecraft\client\web\mods\ModJarInspector.java` line 8462) inflates jar entries with TeaVM's `java.util.zip.Inflater` (jzlib compiled to wasm-gc). The callers are `inspect` (1,202-1,253 ms) and `extractBlockstatePropertiesRec` (1,187-1,270 ms), both under `WebMods.activateEnabledMods`, at 69.5-73.5 s. A recipe cannot reach this (section 1). A later engine item could time jzlib-in-wasm against the translator's JS inflater `Po` or the browser's `DecompressionStream`, which is asynchronous and so would not fit this synchronous call. Any such change needs a source build and its own byte-equality proof on the 140 jars. I did not check whether the same entries are also inflated elsewhere in the start.
- **fastutil `IntOpenHashSet` in FontManager (about 1.6 s)** is Minecraft's and Quick Pack's own work, compiled into the engine. It was left alone.
- **`jn` (716-756 ms), `Sa` (640-682 ms), `gt` (492 ms), `resolveClassName` (414-418 ms), `We` (308-310 ms):** each piece is smaller than the wrapper, and none has an exact cut as short as 620. `jn` is first-use compilation, which only a saved-code cache could remove, and that is out of scope here.
- **`wasm-to-js` (1,140-1,192 ms)** is the cost of each hooked call crossing from wasm to JS. Removing it would mean not hooking, which would change what runs.

## 7. Builds (both pages, b93-32 line + `D\recipes`)

`D\tools\build.ps1 -kind lithium|plain` is B32's build script with `D\recipes` added as the last extra dir and tag `S32`. Builder: `H\SRC3-b93-source-190\tools\build22.py`.

| | lithium | plain |
|---|---|---|
| page | `D\build\webcraft-v31-preview-b93-32-s32-lithium.html` | `D\build\webcraft-v31-preview-b93-32-s32.html` |
| bytes | 134,739,535 | 134,739,535 |
| sha256 | `403C6E77C50DDCAD9E94DCEDCE5340BE4CB9F19D4ED230ECDDD25A882F839CB0` | `5E11A02B42A646732FAAD373CF4EF14A6C914AAA2B79DF6A3C515F95178BF87A` |
| recipes ok / FAIL / skip | 315 / 0 / 1 (b93-32: 310 / 0 / 1) | 315 / 0 / 1 |
| S32-620a..e | each `exact x1 renamed {}` | each `exact x1 renamed {}` |
| only skip | `S1-023-remap-scan-indexof` (the known skip) | same |
| syntax | `syntax check: ok 11 scripts` | `syntax check: ok 11 scripts` |
| build | `D\logs\build-lithium.log`, exit 0, 68 s | `D\logs\build-plain.log`, exit 0, 65 s |

Page diff against b93-32 (`H\B32-b93-32-build\tools\pagediff.py`; outputs `D\logs\pagediff-lithium.txt`, `pagediff-plain.txt`): only chunk `p-jvm` differs, and only its member `js_translator`. 3 inline scripts and 12 `js_all` members are unchanged, and `js_bridge` is byte-equal. b93-32's translator plus the 5 entries (each x1) equals the new translator after cache-tag normalisation (`True` on both pages). `node --check` (KiroCrew.exe as Node) exits 0 on the translator and bridge of both pages (`D\src\s32L`, `D\src\s32P`). These are test pages and were not copied to the Desktop.

## 8. Browser check for a tester (later, when tests may run)

1. Run a cold start of each page against b93-32 under matched PC load (check the locks folder before each run). Expect `[S32] hooked-method wrapper ...` twice (main realm and server worker), 1 `Reloading ResourceManager`, 0 `Resource reload failed`, 0 `Compose scene ... failed`. Compare the pass-1 `[S15] long browser task: at least X s from Y s` line with b93-32's.
2. Make a profiler pair (Profiler domain only, as in S21 `run.ps1 -script prof`), with b93-32 and the 620 page sharing the PC in the same way. Slice pass 1 with `D\tools\slice.py` + `D\tools\rank.py` and compare `r @s19` self time (b93-27+540 had 1,177 ms). Expect it to drop by several hundred ms while the controls (`Sa`, `jn`, `resolveClassName`) stay within the noise.
3. Check what the watchers do: mod blocks and items show up (creative inventory search for a mod block), joining localhost:25599 works and you stay 5 minutes, and Settings stay after F5. Webcraft's registry and compat watchers run through `preWatch`/`postWatch`, so these checks cover the listener path.

## 9. Reproduce

```
cd D
python tools\mk620.py
$env:ELECTRON_RUN_AS_NODE='1'
& 'C:\Program Files\KiroCrew\KiroCrew.exe' tools\test620.js recipes\620-S32-hook-listener-gen.json
& 'C:\Program Files\KiroCrew\KiroCrew.exe' tools\bench620.js recipes\620-S32-hook-listener-gen.json 7
python tools\apply.py ..\B32-b93-32-build\src\b32L\jvm_js_translator.js recipes\620-S32-hook-listener-gen.json src\b32L-620-translator.js
& 'C:\Program Files\KiroCrew\KiroCrew.exe' --max-old-space-size=8192 tools\refs.js src\b32L-620-translator.js "tn,an,S32tg,S32ag" "let tn=new Map,an=new Map,S32tg=0,S32ag=0;"
powershell -File tools\build.ps1 -kind lithium ; powershell -File tools\build.ps1 -kind plain
# profile slicing (s21prof1: profiler started 1.8 s after Chrome start)
python tools\slice.py ..\S21-b93-startup-profile\logs\s21prof1.cpuprofile 1.8 45.0 73.5 logs\pass1 <webcraft-b93src>\build\mod-engine\classes263m.wasm.funcmap 2137
java -cp <teavm-core.jar>;<teavm-relocated-libs-hppc.jar>;<teavm-interop.jar> tools\Names.java <webcraft-b93src>\target_teavm_263\javascript-wasm-gc\wasm-gc\classes263m.wasm logs\pass1.wasmidx.txt logs\pass1.wasmnames.txt
python tools\rank.py logs\pass1 70 ; python tools\under.py <profile> 1.8 45.0 73.5 logs\pass1 "<frame regex>" 50 [--callers] ; python tools\timeline.py <profile> 1.8 44 74 logs\pass1
```
The TeaVM jars are under `webcraft-b93src\build\teavm\maven\org\teavm\...\0.12.1-browserport.1\`.

Not checked: no browser run, so there is no page-level time, Console scan or watcher behaviour for the 620 pages. The gain is a benchmark estimate capped by the profiled wrapper time. The Inflater cut needs an engine change and was not attempted. Risk: 620 assumes `tn`/`an` are only ever added to. If a later beta adds a `delete` or `clear` or exposes the maps, rerun `refs.js` (it will show the new reference kinds) before carrying 620 forward.
