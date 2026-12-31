# S18: file/resource lookups in b93-25's lobby-build freeze, timed with DevTools closed (item it_14e0b3f2)

Worker: kirocrew-worker, 2026-12-27 11:48 PM to 2026-12-28 about 12:55 AM PST. `S18` = `C:\Users\JJ\.kiro\crew\workspace\webcraft-goal\handover\S18-b93-25-vfs-lookups`, `S17` = `...\handover\S17-b93-25-lobby-build-freeze`, `H` = `...\webcraft-goal\handover`.
Nothing was written to the Desktop or to another task's folder. S17's tools were copied into `S18\tools` and `S18\t25tools`, and S17's builds were only read. No mod, mixin or feature is switched off, skipped, delayed or stubbed, no value is forced and no time limit was changed. Every lookup gives the same answer as before, and mods or packs changed while the game runs are still seen. The only thing remembered across calls is a pure string parse.

## 1. Short answer

- **The lookups are a real player-facing cost.** With DevTools closed (run `s18L0`, light timers only), `MultiPackResourceManager.getResource` takes **7.1 s of the 28.1 s lobby-build task**. That is 20,835 calls, which fan out to about 1.3 million `ModNioPackResources.getResource` pack probes. Most of it is ESF/ETF sound-variant probes under `SoundManager.play` (6.8 s); EMF model probes under `EntityRenderDispatcher.onResourceManagerReload` (2.4 s) are the rest.
- **Exceptions are no longer a player cost.** With DevTools closed, the whole engine exception path for Lithium's 36,267 caught NPEs costs **0.40 s** in total, about 11 µs each. That is measured from `takeStackTrace` at the throw to the end of the translator's `X()` at the catch. `takeStackTrace` is 0.26 s of it and `X()` 0.09 s, so the wasm throw, unwind and catch landing is **about 0.05 s**. S17 saw this as 3.8 s (catch landing) + 3.4 s (throwing wasm function) under DevTools, so nearly all of that was inspector cost.
- **Recipe 510** (`S18\recipes\510-S18-lookup-fast-paths.json`, 4 entries) makes three of Webcraft's own lookup helpers cheaper, with identical answers. With DevTools closed, the resource lookups went from 7.1 s to **6.0 s** (light timers, `s18L1`). On clean builds the lobby-build task went from 27.4 s to **24.5 s** on the Lithium page and from 26.3 s to **25.2 s** on the plain page (one cold start each; run-to-run noise here is about 1 s).
- **What is left in the lookups (about 6 s).** The largest part is the engine VFS call `x_fsKind` that `File.exists` makes for every `/_modjar/...` probe: about 2 s for 1.3 million calls (1.5 µs each, all inside wasm). JS cannot skip or cache that call and keep the answers exact, because the engine writes its own files without telling JS (section 6). The rest is Fabric's own path code and Java-to-JS call overhead, spread thin.
- **Biggest other parts of the task.** These are real mod work for a player: Lithium `BlockInfoInitializer.initializeBlockInfo` 4.7 s (`flags` 3.7 s, `pathing` 1.1 s), vanilla `BlockStateBase$Cache.<init>` 4.2 s (35,425 calls), `FontManager.apply` 4.4 s (Quick Pack's `fastSelectProviders`), `WalksyLib.onClientReady` 4.0 s (MSDF font build, FRZ1's area) and `LobbyScene.populate` 1.9 s. None of them is a Webcraft-side cost that I could make cheaper with exact answers inside this budget.

## 2. Measured split, DevTools closed

### 2a. Light timers (`S18\diag-lite\591-S18-diag-lite.json`), run s18L0 = b93-25-lithium + S17 recipe 500 + diag-lite
The Console was read from `chrome_debug.log` with no DevTools client attached. The 1 s logger cannot run during a long task, so one `[S18gap]` line gives the change of every timer across that task. These timers wrap 11 Java methods (few calls) and the exception path, so they add little: the task was 28.1 s here against 27.4 s on the clean build.

Lobby-build gap, `from 57.1 s, 30.4 s` (task `[S15] ... at least 28.1 s from 58.8 s`):

| ms | outer calls | timer | what it is |
|---|---|---|---|
| 28,976 | 4 | `Minecraft.runTick` | everything in the task |
| 7,669 | 1 | `LobbyScene.build` (PolyPlus) | includes Lithium block info |
| 7,533 | 218 | `BlockableEventLoop.pollTask` | queued work, includes the sound play |
| **7,072** | 20,835 | **`MultiPackResourceManager.getResource`** | **resource lookups** |
| 6,753 | 1 | `SoundManager.play` | ESF/ETF variant probes |
| 4,739 / 4,721 | 1 / 1 | `ClientPacketListener.<init>` / Lithium `initializeBlockInfo` | |
| 4,401 | 1 | `FontManager.apply` | Quick Pack font selection |
| 3,952 | 1 | `WalksyLib.onClientReady` | MSDF font build |
| 2,441 | 1 | `EntityRenderDispatcher.onResourceManagerReload` | EMF model probes |
| 1,873 | 1 | `LobbyScene.populate` | |
| **398** | 36,267 | **exception: `takeStackTrace` start to `X()` end** | the whole throw/catch path |
| 256 | 36,341 | `takeStackTrace` | throw-point stack capture (kept for Java) |
| 92 | 36,267 | `X()` | translator catch conversion |

### 2b. Full timers (`S18\diag\590-S18-diag-timers.json`), run s18d1, to split the lookups
This recipe wraps every lookup helper. About 26.5 million timed calls ran inside the task, at about 0.2 µs each: two `performance.now()` calls at 82 ns plus the wrapper. That is why the task grew to 32.0 s. The timed numbers below include that cost. The "real" column subtracts 0.2 µs per nested timed call, so it is an estimate.

Gap `from 60.9 s, 34.9 s`:

| ms (timed) | calls | timer | real, estimate |
|---|---|---|---|
| 12,437 | 20,812 | `MultiPackResourceManager.getResource` | about 7 s (matches 2a) |
| 12,020 | 1,302,791 | `ModNioPackResources.getResource` (Fabric) | |
| 11,565 | 1,302,996 | `ModNioPackResources.getPath` | path code (getPath minus exists and hasAbsentNs) is 3.8 s timed, about 2 s real |
| 6,990 | 1,307,846 | `ModNioPackResources.exists` | |
| 5,637 | 1,308,132 | Webcraft `java.io.File.exists` (bridge `k.exists`) | |
| 3,130 | 1,309,181 | jvmfs `sg.exists` (normalize, vault check, engine) | |
| **2,254** | 1,313,047 | **engine `x_fsKind`** (`eng.kind`) | **about 2.0 s** |
| 1,928 / 1,161 | 5.25 M / 6.57 M | `sg.normalize` / `Dr` | mostly timer cost; Dr's fast path is tiny |
| 1,101 | 1,310,641 | bridge `S()` (mod-jar read) | about 0.6 s |
| 934 | 1,310,251 | bridge `b()` (mod-jar folder test) | about 0.5 s |
| 1,105 | 2,621,372 | bridge `ae()` (`/_modjar/` parse, called by S and b) | about 0.6 s |
| 781 | 1,302,996 | `ModNioPackResources.hasAbsentNs` (Fabric) | about 0.5 s |
| 7 / 6 | 369 / 1,225 | `Files.exists` / `Files.isDirectory` (nio) | Fabric goes through `toFile().exists()` instead |

The chain for each pack probe:
1. Fabric `getPath` runs `basePath.resolve(filename.replace("/", "/")).toAbsolutePath().normalize()`, then `startsWith` and `getFileSystem()`, then `toFile().exists()`.
2. Webcraft's `File.exists` is `sg.exists(path)` (engine `x_fsKind`) `|| !!S(path)` (mod-jar index) `|| b(path)` (mod-jar folder index).
3. Before recipe 510, `S()` inflated an existing jar entry just to test that it exists, and `S()` and `b()` each parsed the same `/_modjar/<mod>/<rel>` string again.

## 3. Recipe 510: `S18\recipes\510-S18-lookup-fast-paths.json` (4 entries)

sha256 `F741555C59474C45D891D078768064A445AA354506F96E852079D456EA13E76A`. Generator: `S18\tools\mk510.py`, which checks that every anchor occurs exactly once in `S18\src\s17L`. That folder is the dump of b93-25-lithium + S17 recipe 500, made by `S18\tools\dump.py`.

| id | target | change | why the answer is the same |
|---|---|---|---|
| `S18-510a-replace-same-text` | `jvm:js_translator.js`, `String.replace(CharSequence,CharSequence)` | `if(e===n)return a;` before the split/join | Replacing a text with the same text gives an equal string. The empty-target case was checked too. Fabric calls `filename.replace("/", "/")` on every probe. |
| `S18-510b-modjar-parse-last` | `jvm:js_bridge.js`, `ae()` | remembers the last input string and its parsed `{modId, rel}`, and returns a fresh copy | `ae` is a pure function of its string argument. Because a copy is returned, callers cannot change the remembered value. Non-string inputs are not remembered. |
| `S18-510c1-jar-index-presence` | `jvm:js_bridge.js`, new `__s18has()` placed before `b()` | tests whether a mod-jar file exists with `C._modFiles.size(mod, rel) >= 0` | `S()` returns `C._modFiles.read(mod, rel)` whenever that is not `undefined`. `read` is non-null exactly when the jar entry (or Webcraft's synthesized item entry) exists, which is exactly when `size` is >= 0. `size` reads the jar's index and does not inflate. If the index does not know the mod (`undefined`), or the mod id is `minecraft`, it calls `S()` as before. |
| `S18-510c2-file-exists-uses-index` | `jvm:js_bridge.js`, `java.io.File.exists` / `isFile` | `!!S(path)` becomes `__s18has(path)`; the same three sources are asked in the same order | As above. It logs once: `[S18] resource lookups: String.replace same-text fast path, /_modjar/ path parse remembered, File.exists asks the jar index instead of reading the entry` |

Changes while the game runs: `C._modFiles` reads the live mod table on every call, and the engine is still asked on every call. So mods or packs added, removed or changed while the game runs are seen exactly as before. One edge case differs: if a jar entry is corrupt and inflating it would throw, `File.exists` now returns true instead of throwing. Reading that file still throws, as before.

Offline check: `python S18\tools\test510.py` runs the old and new `ae` and the old and new replace on 73 cases in KiroCrew's Node. Result: `cases 73 diffs 0`.

Placement: as the last extra dir, after S17's: `SRC3_EXTRA_DIRS = H\SRC3-b93-source-190\recipes;H\B25-b93-25-build\recipes;H\FPS1-b93-23-lobby-fps\recipes;S17\recipes;S18\recipes`. It applies to both pages, because the translator and bridge code are shared.

Measurement-only recipes, **do not fold these in**:
- `S18\diag\590-S18-diag-timers.json`: 17 entries.
- `S18\diag-lite\591-S18-diag-lite.json`: 3 entries.

Both come from `S18\tools\mkdiag.py`; set `S18_LITE=1` for the light one.

## 4. Before / after

### 4a. Cold starts from clean storage, no DevTools client (`S18\tools\nocdp.py`, 141 jars, headed, one test browser at a time)
Before = S17's test builds (b93-25 + recipe 500). After = the same + recipe 510. "Lobby screen" is the first `[B93-7] screen -> ...PolyPlusLobbyScreen` line, in seconds after Chrome was started (`S18\tools\lobbytime.py`).

| | s18N0L: Lithium, before | **s18N1L: Lithium, after** | s18N0P: plain, before | **s18N1P: plain, after** |
|---|---|---|---|---|
| lobby screen, s | 110.2 | **104.6** | 105.7 | **104.6** |
| lobby-build long task ([S15]) | at least 27.4 s from 61.6 s | at least **24.5 s** from 60.2 s | at least 26.3 s from 58.8 s | at least **25.2 s** from 60.5 s |
| `Reloading ResourceManager` | 1 | **1** | 1 | **1** |
| `Resource reload failed` / `Compose scene for PolyPlusLobbyScreen failed` / `WebGPU failed` | 0 / 0 / 0 | **0 / 0 / 0** | 0 / 0 / 0 | **0 / 0 / 0** |

With the light timers (the same builds + diag-lite, Lithium, s18L0 -> s18L1):
- `MultiPackResourceManager.getResource` in the task: **7,072 ms -> 5,990 ms**.
- Lobby-build task: 28.1 s -> 26.3 s.
- `SoundManager.play`: 6,753 -> 5,931 ms.
- `EntityRenderDispatcher.onResourceManagerReload`: 2,441 -> 2,176 ms.

### 4b. Harness runs (Playwright/CDP attached), clean profile, S18's t25tools copy, step file `S18\t25tools\s18.repl.txt`

| | **s18H1L: S18 Lithium** | S17's s17L1 (Lithium + 500), for reference | **s18H1P: S18 plain** | S17's s17P1 (plain + 500), for reference |
|---|---|---|---|---|
| lobby ready (`PolyPlusLobbyScreen`, no overlay, showing 1), s | **115.2** | 107.6 | **118.5** | 100.1 |
| lobby-build long task ([S15], DevTools attached) | at least **33.4 s** from 64.1 s | at least 34.2 s | at least **34.8 s** from 65.7 s | at least 28.1 s |
| `Reloading ResourceManager` (whole run) / page loads | **1 / 1** | 1 / 1 | **1 / 1** | 1 / 1 |
| WebGPU (eval) | **`webgpu-ok`, `webgpuFailed` null** | same | **`webgpu-ok`, null** | same |
| Right Shift -> OneConfig | **opened** (`[B93-7] screen -> ...OneConfigUIScreen` at 156.5 s; Escape back to the lobby at 164.1 s; shot `S18\shots\s18H1L-oc1.png`) | opened | **opened** (165.1 s; back at 166.9 s; `S18\shots\s18H1P-oc1.png`) | opened |
| lobby rAF-FPS, 6 samples over a 180 s stay | **50.4-56.5** | 49.4-56.4 | **49.5-56.5** | 48.2-56.6 |
| `Compose scene ... failed` / `Resource reload failed` / `WebGPU failed` / `RENDERER CRASH` / `JVM loop time budget exceeded` | **0/0/0/0/0** | 0/0/0/0/0 | **0/0/0/0/0** | 0/0/0/0/0 |
| errors / pruned / leftout (harness RESULT) | 92 / 2 / 10 | 92 / 2 / 10 | 92 / 2 / 10 | 92 / 2 / 10 |

Harness timings include DevTools' stack-capture cost on every exception, which swings by several seconds between runs (S17 measured t25P at 45.0 s and s17P1 at 28.1 s on the same plain build). These runs show behaviour: OneConfig, FPS, WebGPU, one reload. They are not the speed proof; 4a is. `Mojang rejected this session` 1 and `device lost` 2 appear in both S17's s17L1 and these runs (offline test account, harness GPU), so they are not new.

## 5. Commands and raw lines

Builds were run from `H`, with 16.4-16.7 GB free before each, using `powershell -File S18\tools\build.ps1 -name <name> -kind lithium|plain -dirs "<S18 subdirs>"`. That script sets `SRC3_STOCK=H\SRC3-b93-source-190\build\stock-b93-190-hybrid.html`, sets `SRC3_EXTRA_DIRS` as in section 3 plus the named S18 dirs, sets `SRC3_TAG=S18`, and runs `SRC3-b93-source-190\tools\build22.py`. In every build log, all S18 entries show `exact x1 renamed {}` and the log ends with `syntax check: ok 11 scripts`.

| file (`S18\build\`) | S18 dirs | bytes | sha256 |
|---|---|---|---|
| `webcraft-v31-preview-b93-25-s18-lithium.html` | recipes | 134,730,431 | `5CD7BDB701AE480A8B9D3C1D7C647C064437E00AE14D94EE3F1CD34D70A59751` |
| `webcraft-v31-preview-b93-25-s18.html` | recipes | 134,730,427 | `73BF9F1DE524CF61E99D727F843A960B865CB6578EF12C8C4E127EB9530BD07B` |
| `s18-diag-lithium.html` | diag | 134,740,415 | test only |
| `s18-lite0-lithium.html` / `s18-lite1-lithium.html` | diag-lite / recipes + diag-lite | 134,732,603 / 134,732,951 | test only |

These are test builds; the build task makes the real next pages.

Runs:
```
python S18\tools\nocdp.py <tag> <page> 200        # DevTools closed; Console -> S18\logs\<tag>.chrome_debug.log
python S18\tools\parse.py S18\logs\<tag>.chrome_debug.log 20 60   # [S18gap] / [S18q] timer tables
python S18\tools\lobbytime.py <tag> ...
powershell -File S18\t25tools\gate.ps1 -tag <tag> -html <page> -extra H\FRZ1-msdf-glyph-sdf\webcraft-awt-standins.jar -max 1500 -steps "until:S18\t25tools\probe-ready.js:900|startup:first|probe:S18\t25tools\probe-screen.js|shot:lobby0|repl:S18\t25tools\s18.repl.txt"
python S18\t25tools\count.py <tag>
```

| run | page | what | logs |
|---|---|---|---|
| s18d1 | `s18-diag-lithium.html` | full timers, 2b | `S18\logs\s18d1.*` |
| s18L0 / s18L1 | lite0 / lite1 | light timers before / after, 2a and 4a | `S18\logs\s18L0.*`, `s18L1.*` |
| s18N0L / s18N1L / s18N0P / s18N1P | S17 Lithium / S18 Lithium / S17 plain / S18 plain | clean cold starts, 4a | `S18\logs\<tag>.stdout`, `<tag>.chrome_debug.log` |
| s18H1L / s18H1P | S18 Lithium / S18 plain | harness, 4b | `S18\logs\<tag>.stdout`, `.console.log`, `.gate.txt`, `.mem.tsv`; `S18\shots\<tag>-*.png` |

Gates and cleanup:
- Every run started with 16.4-16.7 GB free and no other test browser running (no `chrome.exe` with a `webcraft-goal` profile).
- The harness runs also went through `gate.ps1`, which checks the lock count and 7 GB free, and rechecks 10 s later.
- Only one of my browsers ran at a time. `nocdp.py` ends only the pid it started (`taskkill /T`), and Playwright closes its own browser.
- Every `S18\prof-*` profile was deleted (`profile deleted True` in each nocdp stdout; `Test-Path` is False for the harness profiles).

Raw [S15] lobby-build lines (DevTools closed):
```
s18L0   [S15] long browser task: at least 28.1 s from 58.8 s after page open (4767 loop checks; background threads 3.4 s; sleepers' clock moved ahead 12.7 s)
s18L1   [S15] long browser task: at least 26.3 s from 61.7 s after page open (4758 loop checks; background threads 3.5 s; sleepers' clock moved ahead 18.6 s)
s18N0L  [S15] long browser task: at least 27.4 s from 61.6 s after page open (4652 loop checks; background threads 3.2 s; sleepers' clock moved ahead 9.1 s)
s18N1L  [S15] long browser task: at least 24.5 s from 60.2 s after page open (4706 loop checks; background threads 3.2 s; sleepers' clock moved ahead 11.2 s)
s18N0P  [S15] long browser task: at least 26.3 s from 58.8 s after page open (4720 loop checks; background threads 3.3 s; sleepers' clock moved ahead 15.0 s)
s18N1P  [S15] long browser task: at least 25.2 s from 60.5 s after page open (4762 loop checks; background threads 3.4 s; sleepers' clock moved ahead 14.3 s)
s18d1   [S15] long browser task: at least 32.0 s from 62.1 s after page open (4653 loop checks; background threads 3.2 s; sleepers' clock moved ahead 16.8 s)
s18H1L  99.9 info [S15] long browser task: at least 33.4 s from 64.1 s after page open (4681 loop checks; background threads 3.5 s; sleepers' clock moved ahead 9.1 s)
s18H1P 103.0 info [S15] long browser task: at least 34.8 s from 65.7 s after page open (4720 loop checks; background threads 3.5 s; ...)
```
The raw timer lines are the `[S18gap] from 57.1 s, 30.4 s: {...}` line (s18L0), the `[S18gap] from 60.2 s, 28.4 s: {...}` line (s18L1) and the `[S18gap] from 60.9 s, 34.9 s: {...}` line (s18d1) in the logs; `parse.py` prints them as the tables above. Timer cost line: `[S18] diag timers on (measurement build), performance.now() call 82 ns`.

## 6. What is left

- **Engine `x_fsKind` for `/_modjar/` paths, about 2 s.** `File.exists` must ask the engine, because the engine's VFS could in principle hold a file under that path. A JS-side cache of the engine's answer would be wrong after any engine-side write. The engine's own Java code in wasm writes files without telling JS; the mod-data saver finds changes by scanning. So an exact fix needs the engine. Either of these would take most of the 2 s off:
  - (a) a cheap export that says whether any engine path starts with `/_modjar/`, or a write counter that JS can compare;
  - (b) `x_fsKind` answering `/_modjar/` paths before its path conversion.

  This is a change to the Webcraft engine, not a recipe on the JS side.
- **Fabric's per-probe path work, about 2 s.** `resolve`, `toAbsolutePath`, `normalize`, `startsWith`, `getFileSystem` and `toFile` each make a Path or File object through `Wt.makeObj` and the translated-call machinery. Each piece is well under 1 µs, so each further change there would save a few hundred ms at most.
- **Mod work, real and kept:**
  - Lithium flags/pathing: 4.7 s. With DevTools closed, exceptions are only 0.4 s of it.
  - Vanilla `BlockStateBase$Cache.<init>`: 4.2 s.
  - Quick Pack font selection: 4.4 s.
  - Walksy MSDF: 4.0 s.
  - PolyPlus `populate`: 1.9 s.
- Recipe 500 (S17) and recipe 510 are independent; 510 was built and run on top of 500.

## 7. Not checked, risks

- F5 / warm start, Settings, world join and multiplayer were not run with recipe 510. A separate chat tests the folded build.
- There was one cold start per page and per side. The lobby-build task varies by about 1 s between identical runs here: S17's s17N1 gave 27.0 s and s18N0L gave 27.4 s on the same build. So the page savings (2.9 s Lithium, 1.1 s plain) mean "about 1-3 s". The timer numbers (7.1 -> 6.0 s in the lookups) are the direct measurement.
- The corrupt-jar-entry edge case in section 3 (exists returns true instead of throwing). No such entry was seen.
- The full-timer split (2b) includes timer cost, and its "real" column is an estimate. The light timers (2a) give the player-facing numbers.
- In the harness runs the plain page's DevTools-attached task (34.8 s) was slower than S17's s17P1 (28.1 s). That number swings with the inspector's capture cost (section 4b) and is not a player-facing number; the no-DevTools plain runs (4a) show 26.3 -> 25.2 s.
