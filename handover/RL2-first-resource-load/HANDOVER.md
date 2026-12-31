# RL2: first resource load (pass 1) breakdown, and an engine patch that removes install()'s second inspect of every mod jar (item it_db603661)

Worker: kirocrew-worker, 2026-12-28 from 1:50 PM PST (budget 90 min). `D` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RL2-first-resource-load`, `H` = `...\webcraft-goal\handover`, `E` = `H\ENG1-engine-patch-stage`.
Offline only: no browser, CDP, test Chrome, InitTest, engine build or Desktop copy. No other hand-over's files were edited (`E\src` was only read, plus one `git apply --check`). Nothing is switched off, skipped, forced or stubbed: every mod jar is still inspected, and the only thing removed is a second inspect whose answer is proven equal to the first.

## 1. Short answer

- **Pass 1** is the `[S15]` long task of 28.5 s profiled (about 21-24 s unprofiled), 45.0-73.5 s after Chrome start in `H\S21-b93-startup-profile\logs\s21prof1.cpuprofile` (b93-27-lithium, the only whole-start profile; b93-34s has the same engine and the same pass-1 code paths, plus 540/620). Breakdown in section 2.
- Already cut by earlier items, not redone: the hooked-method wrapper `r` (S32 recipe 620, in b93-34s) and the blockstate scan's second inflate of every nested jar (S34 engine patch, in `E`'s staged tree, 1,287 ms profiled).
- **Next biggest exact cut: install() inspects all 140 jars a second time.** A11's fold (`WebMods.foldExtractedPacksIntoFirstLoad`, called from `WebMain` before Minecraft starts) runs `scanStorage(null)`, which reads and inspects every stored jar (1,390 ms at 38-40 s, before pass 1). About 30 s later `WebMods.install()` runs `scanStorage(preloaded)`, which reads and inspects every jar again: **1,444 ms in `scanStorage`, of which 1,337 ms is `ModJarInspector.inspect`, inside pass 1** (69.5-71.3 s; 1,081 ms of it is jzlib `Inflater.inflate` self time; `D\logs\u-scan.txt`). On the JVM the second pass inflates exactly the same 892 entries / 286 MB as the first (`D\logs\count-old.txt`: every install-phase read is a repeat).
- **Fix** (`D\RL2-stored-inspect.patch`, engine source, 4 files): `ModJarInspector.inspectStored(name, bytes, writes)` keeps the last inspect result per stored file name, with a write count taken just before the file was read. A new `StoredModWrites` counter is fed by WebSaves' existing tracking file system: every write, create, delete or move that may touch a file directly in `/config/mods` adds one. If the count is unchanged and the length is equal, no write reached the folder between the two reads, so the bytes are equal, and since inspect is a pure function of (name, bytes) and `ModInfo` is immutable, the stored `ModInfo` is handed back. S34's blockstate records are re-attached to the new array, so S34's saving still applies. Anything unproven (count changed, tracker not installed yet, or any file ever moved into the folder) runs inspect as before.
- **Checks (section 4):** real 140-jar pack, fold + install + blockstate sequence: old vs new dumps byte-identical (sha256 `CE154BE1...11A2`), install-phase entry reads **892 -> 0**. Write-tracking property test on TeaVM's own `InMemoryVirtualFileSystem` with the tracker classes cut verbatim from the new `WebSaves.java`: 0 violations in 39,671 checks. **Three deliberately broken versions are all caught.** The repo's `scripts/test_mod_jar_inspector.py` passes on the new sources. `git apply --check` on `E\src` exits 0.
- **Expected saving (estimate, not measured in a browser):** about **1.0-1.1 s** of main-thread time in pass 1 on this PC (1,337 ms profiled / 1.2-1.35 profiler factor), more on a Chromebook in proportion. JVM: install's inspect 820-872 ms -> 53-54 ms in the first round of each run (`D\logs\timing.txt`).

## 2. Pass-1 breakdown (s21prof1, 28,500 ms sampled, 0 ms idle)

Phases (S32's timeline `H\S32-resource-pass1\logs\pass1.timeline.txt`, sums of 1-s buckets) and what is inside each (`H\S32-resource-pass1\logs\u-*.txt`, `D\logs\u-sprite.txt`, `D\logs\u-scan.txt`, `D\logs\hooks-pass1.txt`):

| rank | phase | ms profiled | inside | status |
|---|---|---|---|---|
| 1 | `Minecraft.<init>` before the reload (45-49 s) and its tail (69 s) | 6,409 | head 4,500 ms is 67.6% translator: first-use method compile `jn` 456, JS DEFLATE `Po` 210, class setup (`_ensureInitialized`, `resolveClassName`, ICs) | first-use compile; only a saved-code cache could remove it (out of scope, S32 section 6) |
| 2 | `BlockStateModelLoader` (56-62 s) | 6,202 | translator 2,266 (wrapper `r` 523, `We` 243, `resolveClassName` 237, `icCheckCast` 198), mod code 1,140, Minecraft 917, boundary 533. Hot path: `SimpleModelSelectors.lambda$instantiate$0` calls a hooked method whose compiled body is a 5-deep `jvm__` chain (`D\logs\hooks-pass1.txt`; the chain is mod/transformed game code, the ids are not stable across runs so the mod is not named) | mod and Minecraft work plus per-call crossing cost; wrapper part already cut by 620 |
| 3 | `FontManager.finalizeProviderLoading` (Quick Pack, 62-67 s) | 5,319 | Minecraft/fastutil 2,103 (`IntOpenHashSet.add` 604 + `rehash` 595 in `CodepointMap.keySet`), background threads stepped in Quick Pack's loop (QP1's `__qp1Step`) 1,229, Quick Pack compiled code 532, engine glue 716 | mod/Minecraft work; presizing the sets would change their iteration order, so not exact |
| 4 | `SpriteLoader` (50-55, 67-69 s) | 4,279 | almost all under the hooked wrapper (`r` inclusive 4,219); translator 1,926 (`r` self 890, `gt` 297), mod code 595 | wrapper part cut by 620; rest is mod work |
| 5 | **`WebMods.install` -> `scanStorage` -> `ModJarInspector.inspect`** (69.5-71.3 s) | **1,337** (scanStorage 1,444) | jzlib `Inflater.inflate` 1,081 self, `readLazyEntry`, `indexZipSafe` | **cut by this item (exact)** |
| 6 | `extractBlockstatePropertiesRec` (71-73 s) | 1,287 | jzlib | cut by S34 (staged in `E`) |
| 7 | `SimpleReloadInstance` 1,114, `ModelManager` 1,007, `listResources` 699, `PackRepository.reload` 482, `activateEnabledMods` 351, other 1,172 | | | not analysed further |

By owner over the whole window (S32 `u-all.txt`): translator runtime 38%, wasm Minecraft/library code 13.3%, compiled mod code 12.2%, wasm JDK classes (mostly `Inflater`) 10%, Webcraft engine glue 8.1%, wasm<->JS boundary 6%.

Why rank 5 and not 1-4: ranks 1-4 are larger, but what is left in them is either first-use compilation or the mods' and Minecraft's own work (hash sets, codecs, model baking) plus the cost of each crossing between wasm and JS. None has a cut that keeps every answer the same and is smaller than "do the same work once". Rank 5 is pure Webcraft work done twice on the same bytes.

## 3. The patch

`D\RL2-stored-inspect.patch`, sha256 **`CE46F7DEA7546EDD5E791356550F0417963D575A7C8EE149476B33A2BCC565CF`**, 10,764 bytes, written by `D\tools\mkpatch.py` from `D\src\old` (byte copies of `E\src`'s files) to `D\src\new` (written by `D\tools\make_new.py`, every anchor asserted x1). Base sha256 (= `E\src` today): `WebSaves.java` `E6223D56E487244B...`, `WebMods.java` `26EF0DD02B8A1174...`, `ModJarInspector.java` `7E8C29522FD74667...` (ENG1 + S34).

| file | change |
|---|---|
| `mods/StoredModWrites.java` (new, 70 lines) | `count`, `watching`, `unproven`. `generation()` = count, or -1 before the tracker is installed or after any move into the folder. `touched(path)` adds 1 when `mayTouch(path)`: `/config/mods`, a file directly in it, a folder above it, or any path with a `.`/`..` segment, a backslash or no leading `/`. Deeper paths (`/config/mods/datapacks/...`) and WebMods' own `state.txt` / `modpacks.json` do not count (a write there cannot change a jar's bytes). `movedTo(path)` sets `unproven` for the rest of the session when the destination may touch the folder. |
| `WebSaves.java` (tracker only, +20 lines) | `installFsTracker()` calls `startWatching()`. `TrackingVirtualFile`: `createAccessor` (writable), `createFile`, `createDirectory`, `delete` call `touched`; `adopt` calls `movedTo(destination)` and `touched(source)` (unknown source counts). `TrackingVirtualFileAccessor` works out once whether its path may touch the folder and then counts every `write` and `resize`. Existing dirty tracking is unchanged. |
| `mods/WebMods.java` (2 lines) | `scanStorage`: `long writes = StoredModWrites.generation();` before `WebSaves.readFile`, and `inspectStored(name, bytes, writes)` instead of `inspect(name, bytes)`. The two other `inspect` callers (adding a mod) are unchanged. |
| `mods/ModJarInspector.java` (+45 lines) | `StoredInspect {writes, length, info, blockstateFree}` per file name; `inspectStored` reuses it when `writes >= 0`, equal to the stored reading, and the length is equal, and puts a copy of the stored S34 records under the new array. Otherwise it runs `inspect`, then stores the result with a copy of the S34 records `inspect` just made. |

Why every answer is the same:
- **Same bytes.** After `installFsTracker()`, the provider is the tracker, or ModJarFs wrapping it (`ModJarFs` and `WebSaves` are the only `setInstance` callers; grep in section 6). `TFile`, `TVfs` (nio `Files`), `WebSaves.readFile/writeFile` and the translator's `FileExports` all reach files through the provider. So every write, create, delete and move under `/config/mods` after that point passes one of the hooked tracker methods. The only route the tracker cannot see is an accessor that was opened at another path and whose file was later moved into the folder: any such move makes `generation()` -1 for good. The fold runs inside `WebSaves.restore`'s completion callback, after `installFsTracker()`. Nothing in the start-up order moves files into the folder (the only `adopt` callers are `TFile.renameTo`, `TFiles.move` and `FileExports`).
- **Same result.** `inspect(name, bytes)` reads no outside state (no WebMods, WebSaves, JS, time or random calls; checked by grep). Its only static state is the zip index cache keyed by array identity and S34's records, and it writes nothing else. `ModInfo` has only final fields and unmodifiable lists, so handing back the same object equals a fresh inspect.
- **S34 still works.** The blockstate scan finds its records under install's array, as it did when install's own inspect made them.
- **Memory:** the table holds one `ModInfo` per stored jar (already held by `WebMods.mods`) plus the small S34 record maps. No jar bytes are kept.

A recipe cannot do this: `ModJarInspector` and `WebMods` are Java compiled into the wasm engine and are not engine-hooked methods (the same reason S32 gives for `Inflater`, S32 section 1). So there is no recipe and no page build for this item; it is step 3's engine route.

## 4. Offline checks (`D\tools\prove.ps1` reruns all of them; summary `D\logs\prove.txt`)

### 4a. Real pack, start-up order (`D\tools\Seq.java`, JDK 25, S34's `WebModDynamicRegistry` stand-in)
`Seq real` runs the fold scan (writes reading, fresh copy of each stored jar, inspect or inspectStored, `clearUnzipCache`), then the install scan the same way, then `extractBlockstateProperties` on install's arrays, then `clearUnzipCache`, on the 140 jars in `C:\Users\JJ\Desktop\OneClient_Decompile\input_mods`. It dumps all 23 `ModInfo` fields and every blockstate map that install keeps.

| build | dump sha256 | entry reads after the fold (install + blockstates) | all inflates |
|---|---|---|---|
| old (b93-34s / ENG1 engine) | `CE154BE10687B183D1CD1AA4F3B1513FC8FCDA49619A8244F8ABF005992611A2` | 892 (all repeats) | 1,708 calls, 569,991,872 bytes |
| **new** | **same** | **0** | 854 calls, 284,995,936 bytes |
| brokenNoRecords (S34 records not re-attached) | same | **346** (the blockstate scan inflates 284.6 MB again): caught by the count | 1,188 calls |

Counts come from S34's `instrument.py` + `Probe.java` on each build (`D\logs\count-*.txt`).

### 4b. A changed file between the scans (`Seq change`, `D\logs\change-*.txt`)
Two synthetic jars of equal length that differ in content (mod id `aaaa` vs `bbbb`, STORED entries). Cases: before the tracker is installed, no reuse; fold sees A, then a write to `/config/mods/m.jar`, install sees B, so the result must equal `inspect(B)`; a write elsewhere (`/config/options.txt`), so reuse happens and the result still equals inspect; a different file name, so no reuse; a write and back to A, so A's result.
- new: `RESULT PASS` (reuse seen in the no-write case).
- **brokenNoWrites** (ignores the write count): `RESULT FAIL (2)`, which returns A's `ModInfo` for B. **Caught.**

### 4c. Write tracking (`D\tools\TrackerTest.java`; `D\tools\mktracker.py` cuts `TrackingVirtualFileSystem/File/FileAccessor` verbatim out of each variant's `WebSaves.java`)
Runs on TeaVM's own `org.teavm.runtime.fs.memory.InMemoryVirtualFileSystem` (teavm-classlib 0.12.1-browserport.1). There are 20 seeds x 4,000 random operations on 3 folder files and 7 other files (including `state.txt`, `modpacks.json` and `datapacks/d.zip`): create, overwrite, append, write in the middle, delete, move out and back or onto another name, keep an accessor open and write through it later, plus reads. The property checked is that at two readings with equal `generation() >= 0`, all folder files have the same bytes, read through the raw file system.

| variant | moves on | moves off |
|---|---|---|
| new | 0 violations (19,849 checks; 19,541 unproven after a move into the folder) | **0 violations** in 19,822 checks, 6,499 equal-generation pairs |
| **brokenTracker** (accessor `write` not counted) | 2 violations | **371 violations**: caught |

`mayTouch` path table: 16/16. An earlier draft without the move rule failed this test (1 violation: an accessor opened at `/config/options.txt` kept writing after that file was moved onto `/config/mods/a.jar`), which is why `movedTo` exists.

### 4d. Repo test and compile
- `scripts/test_mod_jar_inspector.py` from scratch root `D\rt-new` (new `ModJarInspector.java`, `WebMods.java`, `StoredModWrites.java`): `Ran 4 tests ... OK`.
- javac on `WebSaves.java` + `WebMods.java` + `ModJarInspector.java` (+ `StoredModWrites.java`) without the TeaVM/Minecraft classpath: 1,318 errors for old and 1,318 for new (all missing outside classes), 0 syntax errors, and no error mentions a new symbol. The full compile and TeaVM link happen in the source build.
- `git -C E\src apply --check -v D\RL2-stored-inspect.patch`: all 4 files `Checking patch ...`, exit 0.

### 4e. Timing (JVM, `D\logs\timing.txt`, 2 runs x 6 rounds per build)
First round of each run (a fresh JVM, like a fresh page): fold 868-883 ms in both. **Install inspect: old 820-872 ms, new 53-54 ms.** Later rounds reuse across "starts" because the table is static in one JVM; a page start does not, so only round 0 counts.

## 5. Fold-in steps (engine build, only when JJ is offline)

1. In `E\src` (ENG1 tree), check the three base files still have the sha256 values in section 3 (`Get-FileHash`). If ENG1/ENG2/S34 changed them since, rerun `python D\tools\make_new.py D\src` after copying the new bases into `D\src\old`, then `python D\tools\mkpatch.py`, then `powershell -File D\tools\prove.ps1` (about 4 min, under 3 GB).
2. `git -C E\src apply C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RL2-first-resource-load\RL2-stored-inspect.patch` (check the sha256 first). It touches only Webcraft's own files (no Mojang twin), so `patches/manifest.json` and `verify_patches_composition.py` are not involved. Extraction output does not change, so `DATA_PACK_REVISION` / `ASSET_PACK_REVISION` stay. No `@JSBody` is added.
3. Add a line for RL2 to `E\BUILD.md`'s list (I did not edit ENG1's file). Suggested text is in `D\for-ENG1.md`. Then run the build as `E\BUILD.md` says (`build93-src-eng1.py --only checkout` will report the tree no longer "holds ENG1-engine.patch" exactly; that check needs ENG1's owner to regenerate `ENG1-engine.patch` with RL2 inside, or to run with RL2 applied after the checkout step).
4. Splice and fold into the next preview as `E\BUILD.md` says. Only the engine chunks change. Page recipes are unchanged by RL2.

## 6. Browser check for a tester (later, when tests may run)

1. Cold start of each page against the same stock without RL2, under matched PC load (check the locks folder first). Expect the same `[webmods] installed (N mod(s), ... Java translated ...)` line and the same `[webmods] A11/S8: ...` line, 1 `Reloading ResourceManager`, 0 `Resource reload failed`.
2. Profiler pair (Profiler domain only, as S21's `run.ps1 -script prof`). Slice pass 1 with `H\S32-resource-pass1\tools\under.py ... "WebMods.scanStorage"`. Expect the pass-1 `scanStorage` to fall from about 1,444 ms to about 100 ms (the file reads stay). The fold's `scanStorage` (about 38-40 s) stays about 1.4 s. `[S15]` pass-1 length should drop by about 1 s.
3. Behaviour: the Mods screen lists the same mods with the same names, versions and states. Adding a jar through the Mods screen and reloading shows it (adding writes the folder, so the next scan inspects again). Join localhost:25599 and stay 5 minutes, then check that Settings stay after F5.

Grep used for the provider claim: `Select-String 'VirtualFileSystemProvider\.(get|set)Instance'` over `E\src\target_teavm_263\src\main\java` (setInstance only in `ModJarFs.java:33` and `WebSaves.java:741`).

## 7. Reproduce

```
powershell -NoProfile -ExecutionPolicy Bypass -File C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\RL2-first-resource-load\tools\prove.ps1
python D\tools\mkpatch.py ; git -C E\src apply --check -v D\RL2-stored-inspect.patch
# profile views (s21prof1, profiler started 1.8 s after Chrome start; S32's name maps)
python H\S32-resource-pass1\tools\under.py H\S21-b93-startup-profile\logs\s21prof1.cpuprofile 1.8 45.0 73.5 H\S32-resource-pass1\logs\pass1 "WebMods.scanStorage" 12
python D\tools\when.py <same profile> 1.8 0 999 H\S32-resource-pass1\logs\pass1 "ModJarInspector"     (when each inspect runs, and its caller)
python D\tools\stacks.py <same profile> 1.8 45.0 73.5 H\S32-resource-pass1\logs\pass1 "lambda.instantiate.0" 6
```

Not checked: no browser run and no source build, so the page-level saving, the TeaVM link of the new code and the real watchers are unverified. The saving is a profile-based estimate (about 1.0-1.1 s here). Risk: the proof assumes every file-system route goes through the provider after `installFsTracker()`. A future direct use of a raw `VirtualFileSystem` saved earlier would break it; the grep in section 6 shows none today. If WebMods renames `STATE_FILE`/`MODPACKS_FILE`, update the two names in `StoredModWrites.mayTouch`; the existing rule would then count those writes, which costs only the saving, not correctness.
